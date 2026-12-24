// ダンゴムシの模型（view3d.js と figs.js の両方で使う）。長さの1＝1cm。頭が +x、せなかが +y
// 体の節は14（頭1・胸7・腹5・尾1＝茨城県自然博物館の資料と同じ数え方）。あしは胸の節ごとに1対で7対14本
// 丸まり方の考え方：どの節も「ちょうつがい」が おなか側にある。k=0 で のびた形、k=1 で 14の節が同じ中心のまわりに ならんで球になる
// 節と節の間（おなか側）はちぢみ、せなか側では、となりの板の下にかくれていた部分（うすい色）が すべり出る
import * as THREE from '../../assets/three/three.module.js';
export const R = 0.3, TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// [種類, のびた時に見える長さ, 丸まった時に受けもつ角度, 板の長さ, 幅, 高さ]
const T = [['head', .15, .62, .205, .74, .80]];
[[.87, .88], [.95, .95], [1, .99], [1, 1], [1, 1], [.98, .98], [.94, .94]].forEach(q => T.push(['per', .108, .58, .206, q[0], q[1] * .95]));
[[.92, .92], [.89, .885], [.845, .84], [.785, .775], [.70, .69]].forEach(q => T.push(['ple', .05, .24, .102, q[0], q[1] * .95]));
T.push(['tel', .09, .40, .135, .57, .55]);
export const SEGS = T.map(q => ({ kind: q[0], sp: q[1], ang: q[2], len: q[3], w: q[4], h: q[5] }));
const MID = 4; { let x = 0; SEGS.forEach((s, i) => { if (i) x -= (SEGS[i - 1].sp + s.sp) / 2; s.x = x; }); const m = SEGS[MID].x; SEGS.forEach(s => { s.x -= m; }); }
export const HEADX = SEGS[0].x + .13, TAILX = SEGS[13].x - .05;

// 屋根がわらのような板。t=0 がうしろのふち（少し高い）、t=1 が前（となりの板の下にもぐる）
const DR = t => t < .53 ? .002 - .015 * Math.exp(-Math.pow(t / .09, 2)) - .017 * Math.pow(t / .53, 1.7) : -.015 - .009 * (t - .53) / .47;
export function plateGeo({ len = .2, r = R, nu = 26, th = .009, ts = [0, .03, .08, .18, .32, .44, .53, .76, 1], rad = null, phi = Math.PI / 2 * .985, taper = .3, inner = true, flare = .035, vmax = 1 } = {}) {
  const P = [], N = [], U = [], I = [], nv = ts.length - 1, rr = rad || (t => r + DR(t));
  const pt = (i, j, d) => { const s = 2 * i / nu - 1, a = s * phi, t = ts[j], q = Math.pow(Math.abs(s), 4), k = Math.max(.001, rr(t) - d); return [len * (t * (1 - taper * q) + taper * .32 * q), k * Math.cos(a), k * Math.sin(a) * (1 + flare * q)]; };
  const grid = (d, flip) => { const b = P.length / 3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { P.push(...pt(i, j, d)); U.push(i / nu, ts[j] * vmax); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = b + j * (nu + 1) + i, c = a + nu + 1; flip ? I.push(a, c, a + 1, a + 1, c, c + 1) : I.push(a, a + 1, c, a + 1, c + 1, c); } };
  grid(0, false);
  if (inner) {
    grid(th, true);
    const rim = (f, g, n) => { const b = P.length / 3; for (let i = 0; i <= n; i++) { P.push(...f(i, 0), ...f(i, th)); U.push(g(i)[0], g(i)[1], g(i)[0], g(i)[1]); } for (let i = 0; i < n; i++) { const a = b + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } };
    rim((i, d) => pt(i, 0, d), i => [i / nu, .01], nu); rim((i, d) => pt(nu, i, d), i => [1, ts[i]], nv); rim((i, d) => pt(0, nv - i, d), i => [0, ts[nv - i]], nv);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals(); return fit(g, len);
}
// 前のはし・うしろのはしを、となりの板の大きさに合わせてすぼめる形（動かすときに0〜1で足す）
function fit(g, len) { const p = g.attributes.position, A = [], B = [], C = []; for (let i = 0; i < p.count; i++) { const t = p.getX(i) / len, a = -sm(.12, .5, t), b = -(1 - sm(0, .42, t)), c = -sm(.48, .95, t); A.push(0, p.getY(i) * a, p.getZ(i) * a); B.push(0, p.getY(i) * b, p.getZ(i) * b); C.push(0, p.getY(i) * c, p.getZ(i) * c); } g.morphAttributes.position = [new THREE.Float32BufferAttribute(A, 3), new THREE.Float32BufferAttribute(B, 3), new THREE.Float32BufferAttribute(C, 3)]; g.morphTargetsRelative = true; return g; }
// 真ん中で切った時の「切り口」（板の厚みが見える帯）
function cutGeo(len, rr, th, n = 14) { const P = [], I = []; for (let i = 0; i <= n; i++) { const t = i / n, q = rr(t); P.push(len * t, q, 0, len * t, q - th, 0); if (i < n) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return fit(g, len); }

let TEX = null;
function bodyTex() {   // せなかの板の色：つやのある灰色に、うすい黄色のまだら。t>0.53 は ふだん かくれている うすい色の所
  if (TEX) return TEX; const W = 512, H = 128, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const y = v => (1 - v) * H; const l = g.createLinearGradient(0, H, 0, 0); l.addColorStop(0, '#8b9198'); l.addColorStop(.025, '#6d747d'); l.addColorStop(.06, '#3f4751'); l.addColorStop(.3, '#363d47'); l.addColorStop(.63, '#262b33'); l.addColorStop(.69, '#a08f74'); l.addColorStop(.76, '#c9b797'); l.addColorStop(1, '#d9c9aa'); g.fillStyle = l; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 260; i++) { const u = rnd() * W, v = .06 + rnd() * .42; g.fillStyle = `rgba(${rnd() < .5 ? '150,158,168' : '18,22,28'},${.10 + rnd() * .16})`; g.beginPath(); g.ellipse(u, y(v), 3 + rnd() * 9, 2 + rnd() * 5, 0, 0, 7); g.fill(); }
  for (const u0 of [.3, .4, .5, .6, .7]) for (let i = 0; i < 3; i++) { const u = (u0 + (i - 1) * .017 + (rnd() - .5) * .01) * W, v = .30 + (rnd() - .5) * .07, rr = 7 + rnd() * 7, q = g.createRadialGradient(0, 0, 0, 0, 0, 1); q.addColorStop(0, 'rgba(206,188,128,.62)'); q.addColorStop(1, 'rgba(206,188,128,0)'); g.save(); g.translate(u, y(v)); g.scale(rr, rr * 2.1); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore(); }
  for (const x of [0, W]) { const q = g.createLinearGradient(x, 0, x ? W - 46 : 46, 0); q.addColorStop(0, 'rgba(190,176,150,.75)'); q.addColorStop(1, 'rgba(190,176,150,0)'); g.fillStyle = q; g.fillRect(x ? W - 46 : 0, 0, 46, H); }
  TEX = new THREE.CanvasTexture(c); TEX.colorSpace = THREE.SRGBColorSpace; TEX.anisotropy = 4; return TEX;
}
const std = (color, o = {}) => new THREE.MeshStandardMaterial({ color, roughness: .5, metalness: 0, ...o });
export const CUTCOL = [0xf2a33c, 0x2f9fb3];   // 切り口の色（となりと区別するための色）

export function makeMushi({ env = null, tint = 0xffffff } = {}) {
  const root = new THREE.Group(), spinG = new THREE.Group(); root.add(spinG);
  const shell = new THREE.MeshPhysicalMaterial({ map: bodyTex(), color: tint, roughness: .42, metalness: .0, clearcoat: .55, clearcoatRoughness: .25, envMap: env, envMapIntensity: .55, side: THREE.DoubleSide });
  const flesh = std(0xd99a86, { roughness: .7, side: THREE.DoubleSide }), belly = std(0xd8cdb9, { roughness: .55, side: THREE.DoubleSide }), legM = std(0xb7a58a, { roughness: .42, envMap: env, envMapIntensity: .6 }), dark = std(0x14171b, { roughness: .15, envMap: env });
  const white = std(0xffffff, { roughness: .6, emissive: 0xffffff, emissiveIntensity: .12, side: THREE.DoubleSide }), cutM = CUTCOL.map(c => std(c, { roughness: .8, side: THREE.DoubleSide, emissive: c, emissiveIntensity: .25 })), cutF = std(0xf3b7a5, { roughness: .9, side: THREE.DoubleSide, emissive: 0xf3b7a5, emissiveIntensity: .2 });
  const G = { per: plateGeo({ len: SEGS[1].len }), ple: plateGeo({ len: SEGS[8].len, ts: [0, .05, .2, .53, 1] }) };
  const headR = t => (R + DR(Math.min(.5, t))) * (t < .45 ? 1 : Math.sqrt(Math.max(.02, 1 - Math.pow((t - .45) / .56, 2) * .92))), telR = t => (R - .02 * sm(.5, 1, t)) * Math.max(.02, Math.pow(Math.sin(Math.min(1, t * 1.25) * Math.PI / 2), .62));
  G.head = plateGeo({ len: SEGS[0].len, rad: headR, ts: [0, .03, .15, .35, .5, .62, .74, .84, .92, .97, 1], taper: .12, vmax: .5 }); G.tel = plateGeo({ len: SEGS[13].len, rad: telR, ts: [0, .02, .06, .13, .25, .42, .62, .8, 1], taper: .3 });
  const fl = { per: plateGeo({ len: .118, r: .262, th: .02, rad: () => .262, ts: [0, .5, 1], taper: 0, flare: 0, phi: 1.06 }), ple: plateGeo({ len: .056, th: .02, rad: () => .262, ts: [0, 1], taper: 0, flare: 0, phi: 1.06 }) };
  const cg = { per: cutGeo(SEGS[1].len, t => R + DR(t), .013), ple: cutGeo(SEGS[8].len, t => R + DR(t), .013), head: cutGeo(SEGS[0].len, headR, .013), tel: cutGeo(SEGS[13].len, telR, .013), fper: cutGeo(.118, () => .262, .10, 2), fple: cutGeo(.056, () => .262, .10, 2) };
  const bg = new THREE.SphereGeometry(1, 14, 8);
  const seg = SEGS.map((s, i) => {
    const g = new THREE.Group(); spinG.add(g);
    const plate = new THREE.Mesh(G[s.kind], shell); plate.castShadow = plate.receiveShadow = true; g.add(plate);
    const small = s.kind !== 'per', f = new THREE.Mesh(small ? fl.ple : fl.per, flesh); f.position.x = small ? -.028 : -.059; f.visible = i > 0 && i < 12; g.add(f);
    const c = new THREE.Mesh(cg[s.kind], cutM[i % 2]); c.position.z = .002; c.visible = false; g.add(c); const cf = new THREE.Mesh(small ? cg.fple : cg.fper, cutF); cf.position.set(f.position.x, 0, .001); cf.visible = false; cf.userData.ok = i > 0 && i < 12; g.add(cf);
    const b = new THREE.Mesh(bg, belly); b.scale.set(small ? .034 : .062, .022, s.kind === 'per' ? .2 : .15); b.position.y = .148; g.add(b);
    return { g, plate, f, c, cf, b };
  });
  // 頭：顔・目
  const hd = seg[0].g, face = new THREE.Mesh(bg, std(0x3a4049, { roughness: .4, envMap: env })); face.scale.set(.05, .1, .165); face.position.set(.085, .125, 0); hd.add(face);
  const eyes = []; for (const s of [-1, 1]) for (const [a, x] of [[.95, .015], [.95, .037], [1.08, .026], [.82, .026]]) { const e = new THREE.Mesh(new THREE.SphereGeometry(.0135, 10, 8), dark); e.position.set(x, .243 * Math.cos(a) * .92, s * .225 * Math.sin(a)); hd.add(e); eyes.push(e); }
  // 触角（ひじのように曲がる）
  const ant = [-1, 1].map(s => {
    const mk = (l, r0, r1, par, x) => { const q = new THREE.Group(); q.position.x = x; par.add(q); const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, l, 9), legM); m.rotation.z = -Math.PI / 2; m.position.x = l / 2; m.castShadow = true; q.add(m); const j = new THREE.Mesh(new THREE.SphereGeometry(r0 * 1.12, 9, 7), legM); q.add(j); return q; };
    const a0 = mk(.07, .021, .019, hd, 0); a0.position.set(.10, .125, s * .08); const a1 = mk(.09, .018, .016, a0, .07), a2 = mk(.13, .015, .012, a1, .09), a3 = mk(.10, .010, .004, a2, .13); return { s, a0, a1, a2, a3 };
  });
  // 腹のうら：第1・第2の腹のあしにある白い所（空気をすう所）と、尾のあし
  const lungs = []; for (const i of [8, 9]) for (const s of [-1, 1]) { const m = new THREE.Mesh(bg, white); m.scale.set(.036, .016, .07); m.position.set(0, .088, s * .075); m.rotation.y = s * .25; seg[i].g.add(m); lungs.push(m); }
  for (const i of [10, 11, 12]) for (const s of [-1, 1]) { const m = new THREE.Mesh(bg, belly); m.scale.set(.031, .012, .055); m.position.set(0, .09, s * .058); m.rotation.y = s * .25; seg[i].g.add(m); }
  // あし14本：上・下・つめ
  const lg = new THREE.InstancedMesh(new THREE.CylinderGeometry(.62, 1, 1, 9), legM, 42); lg.castShadow = true; lg.frustumCulled = false; spinG.add(lg);
  const M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), v3 = new THREE.Vector3(), hip = new THREE.Vector3(), foot = new THREE.Vector3(), knee = new THREE.Vector3(), fold = new THREE.Vector3(), pole = new THREE.Vector3(), qz = new THREE.Quaternion(), qy = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1);
  const bone = (n, a, b, r) => { v1.subVectors(b, a); const l = Math.max(.0001, v1.length()); q.setFromUnitVectors(up, v1.divideScalar(l)); v2.addVectors(a, b).multiplyScalar(.5); v3.set(r, l, r); M.compose(v2, q, v3); lg.setMatrixAt(n, M); };
  const S = { H: .085, a: new Float32Array(14), y: new Float32Array(14), th: new Float32Array(14) };
  const A = .085, DUTY = .62, L1 = .115, L2 = .2;
  const api = {
    root, spinG, seg, shell, legM, lungs, flesh, belly, eyes, ant, legs: lg, S, k: 0, look: 'normal', mats: [shell, flesh, belly, white, dark],
    stride: 2 * A / DUTY,
    // o: { x, z, yaw, k(丸まり), gait(あしの位相), go(歩く強さ 0-1), feel(触角の動き), t, pose(体の曲がり: offset→[x,z,yaw]), spin, noLegs, legK(あし14本の見せ方 0-1の配列), spread(節をはなす) }
    update(o) {
      const k = clamp(o.k || 0), t = o.t || 0, go = o.go ?? 0, yaw = o.yaw || 0, spr = o.spread || 0; api.k = k;
      // 横から見た節のならび
      S.a[MID] = 0; S.y[MID] = 0; S.th[MID] = 0;
      for (let i = MID - 1; i >= 0; i--) { const st = (SEGS[i].sp + SEGS[i + 1].sp) / 2 * (1 - k) + spr, d = -k * (SEGS[i].ang + SEGS[i + 1].ang) / 2, m = S.th[i + 1] + d / 2; S.th[i] = S.th[i + 1] + d; S.a[i] = S.a[i + 1] + st * Math.cos(m); S.y[i] = S.y[i + 1] + st * Math.sin(m); }
      for (let i = MID + 1; i < 14; i++) { const st = (SEGS[i].sp + SEGS[i - 1].sp) / 2 * (1 - k) + spr, d = k * (SEGS[i].ang + SEGS[i - 1].ang) / 2, m = S.th[i - 1] + d / 2; S.th[i] = S.th[i - 1] + d; S.a[i] = S.a[i - 1] - st * Math.cos(m); S.y[i] = S.y[i - 1] - st * Math.sin(m); }
      let low = 0; for (let i = 0; i < 14; i++) low = Math.min(low, S.y[i], S.y[i] + R * Math.cos(S.th[i]));
      const bob = go * .006 * Math.sin((o.gait || 0) * 2); S.H = Math.max(lerp(.085, .0, Math.min(1, k * 1.6)) + bob, -low); const bx = o.x || 0, bz = o.z || 0;
      root.position.set(bx, (o.y || 0) + S.H, bz); spinG.quaternion.identity(); if (o.spin) { v1.set(Math.sin(yaw), 0, Math.cos(yaw)); spinG.quaternion.setFromAxisAngle(v1, o.spin); }
      const fx = Math.cos(yaw), fz = -Math.sin(yaw), wide = sm(.1, .95, k);
      for (let i = 0; i < 14; i++) {
        const s = SEGS[i], g = seg[i].g; let px = fx * S.a[i], pz = fz * S.a[i], ps = yaw;
        if (o.pose && k < 1) { const p = o.pose(s.x), e = 1 - k; px += (p[0] - bx - fx * s.x) * e; pz += (p[1] - bz - fz * s.x) * e; ps += (p[2] - yaw) * e; }
        g.position.set(px, S.y[i], pz); g.quaternion.setFromAxisAngle(up, ps).multiply(qz.setFromAxisAngle(Z, S.th[i]));
        const w = lerp(s.w, .985, wide), h = lerp(s.h * .94, .985, wide), xb = lerp(-s.sp / 2 - .014, -R * s.ang / 2 - .02, k), sq = 1 + .04 * Math.sin(Math.PI * k), W0 = j => lerp(SEGS[Math.max(0, Math.min(13, j))].w, .985, wide), mA = i ? Math.max(0, 1 - W0(i - 1) / w) : 0, mB = i < 13 ? Math.max(0, 1 - W0(i + 1) / w) : 0; for (const m of [seg[i].plate, seg[i].c]) { m.morphTargetInfluences[0] = mA; m.morphTargetInfluences[1] = mB; m.morphTargetInfluences[2] = i > 1 ? (1 - mA) * Math.max(0, 1 - W0(i - 2) / W0(i - 1)) * 1.15 : 0; }
        seg[i].plate.scale.set(1, h, w * sq); seg[i].plate.position.x = xb; seg[i].c.scale.set(1, h, 1); seg[i].c.position.x = xb; const nx = SEGS[Math.min(13, i + 1)], pv = SEGS[Math.max(0, i - 1)], fh = lerp(Math.min(s.h, nx.h, pv.h) * .90, .97, wide), fw = lerp(Math.min(s.w, nx.w, pv.w) * .94, .95, wide); seg[i].f.scale.set(1, fh, fw); seg[i].cf.scale.set(1, fh, 1); seg[i].b.scale.z = (s.kind === 'per' ? .235 : .2) * w; seg[i].b.position.y = .148 * h; seg[i].ps = ps;
      }
      // 触角
      const fk = Math.max(.001, 1 - sm(.0, .45, k)), fe = o.feel ?? .4; for (const n of ant) { const w = Math.sin(t * 6.5 + n.s * 1.3) * fe, w2 = Math.sin(t * 8.3 + n.s) * fe; n.a0.scale.setScalar(fk); n.a0.rotation.set(0, -n.s * (.62 + .22 * w), .55 + .1 * w2); n.a1.rotation.set(0, -n.s * .25, .12 + .1 * w); n.a2.rotation.set(0, n.s * (.62 + .1 * w), -1.02 + .16 * w2); n.a3.rotation.set(0, n.s * .1, -.12 + .2 * w); }
      // あし（関節2つの逆算）。ふむ間は うしろへ、もどす間は 持ち上げて前へ。前の節ほど おくれて動くので、波に見える
      const tuck = sm(.0, .42, k), ga = o.gait || 0; let n = 0;
      for (let j = 1; j <= 7; j++) for (const s of [-1, 1]) {
        const g = seg[j].g, w = SEGS[j].w, ps = seg[j].ps, u = ((ga / TAU + j * .17 + (s > 0 ? .5 : 0)) % 1 + 1) % 1; let xs, ys = 0;
        if (u < DUTY) xs = A * (1 - 2 * u / DUTY); else { const e = (u - DUTY) / (1 - DUTY); xs = A * (-1 + 2 * (e * e * (3 - 2 * e))); ys = .036 * Math.sin(Math.PI * e); }
        xs = xs * go + (j - 4) * -.012; ys *= go;
        hip.set(0, .10, s * .10 * w).applyQuaternion(g.quaternion).add(g.position);
        foot.set(g.position.x + Math.cos(ps) * xs + Math.sin(ps) * s * .335 * w, -S.H + ys + .004, g.position.z - Math.sin(ps) * xs + Math.cos(ps) * s * .335 * w);
        if (o.feet) o.feet(j, s, foot, g);
        fold.set(.01, .035, s * .07).applyQuaternion(g.quaternion).add(g.position); foot.lerp(fold, tuck);
        v1.subVectors(foot, hip); const D = Math.min(L1 + L2 - .002, Math.max(.085, v1.length())); v1.normalize(); foot.copy(hip).addScaledVector(v1, D);
        const c = (L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), sn = Math.sqrt(Math.max(0, 1 - c * c)); pole.set(0, 1, s * .9).applyQuaternion(g.quaternion); pole.addScaledVector(v1, -pole.dot(v1)).normalize();
        knee.copy(hip).addScaledVector(v1, L1 * c).addScaledVector(pole, L1 * sn);
        const vis = o.noLegs ? 0.0001 : o.leg7 != null && j === 7 ? Math.max(.0001, o.leg7) : 1; bone(n++, hip, knee, .021 * vis); fold.lerpVectors(knee, foot, .72); bone(n++, knee, fold, .019 * vis); bone(n++, fold, foot, .011 * vis);
      }
      lg.instanceMatrix.needsUpdate = true;
    },
    // あしの色を変える（j=1〜7 → 色）
    legCol(f) { legM.color.setHex(0xffffff); const c = new THREE.Color(); let n = 0; for (let j = 1; j <= 7; j++) for (let s = 0; s < 2; s++) { c.setHex(f(j)); for (let b = 0; b < 3; b++) lg.setColorAt(n++, c); } lg.instanceColor.needsUpdate = true; },
    // 見せ方：normal ふつう／xray すかす／cut まん中で切る（plane は切る面）
    setLook(m, plane) {
      api.look = m; const x = m === 'xray', c = m === 'cut'; shell.transparent = x; shell.opacity = x ? .3 : 1; shell.depthWrite = !x; shell.needsUpdate = true;
      for (const mt of api.mats) { mt.clippingPlanes = c && plane ? [plane] : null; mt.needsUpdate = true; }
      seg.forEach(s => { s.c.visible = c; s.cf.visible = c && s.cf.userData.ok; s.plate.castShadow = !x; });
    },
  };
  api.update({}); return api;
}

// たくさん出す時の軽い模型（1つの形にまとめる）。aLeg = [あしかどうか, 位相]
export function crowd(max, { env = null } = {}) {
  const P = [], N = [], C = [], L = [], col = new THREE.Color();
  const put = (geo, m, color, leg = [0, 0], tip = null) => { const g = geo.index ? geo.toNonIndexed() : geo.clone(); g.applyMatrix4(m); g.computeVertexNormals(); const p = g.attributes.position, n = geo.index ? null : g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(g.attributes.normal.getX(i), g.attributes.normal.getY(i), g.attributes.normal.getZ(i)); if (typeof color === 'function') color(p.getX(i), p.getY(i), p.getZ(i), i); else col.setHex(color); C.push(col.r, col.g, col.b); const w = leg[0] ? clamp((.16 - p.getY(i)) / .16) : 0; L.push(leg[0] * w, leg[1]); } };
  const smooth = (geo, m, fn) => { const g = geo.clone(); g.applyMatrix4(m); g.computeVertexNormals(); const id = g.index.array, p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv; for (const i of id) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); fn(uv.getX(i), uv.getY(i)); C.push(col.r, col.g, col.b); L.push(0, 0); } };
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  SEGS.forEach((s, i) => { const g = plateGeo({ len: s.len * .8, nu: 9, ts: s.kind === 'ple' ? [0, .53] : [0, .12, .53], inner: false, rad: s.kind === 'head' ? t => R * (1 - .28 * t) : s.kind === 'tel' ? t => R * (.45 + .9 * t) : null, taper: .2 }); m4.compose(new THREE.Vector3(s.x - s.sp / 2 - .014, .082, 0), q.identity(), new THREE.Vector3(1, s.h * .94, s.w)); smooth(g, m4, (u, v) => { col.setHex(v < .05 ? 0x9298a0 : v < .2 ? 0x454d57 : 0x2f353e); }); });
  const face = new THREE.SphereGeometry(1, 8, 6); m4.compose(new THREE.Vector3(SEGS[0].x + .06, .19, 0), q.identity(), new THREE.Vector3(.07, .10, .17)); put(face, m4, 0x3a4049);
  const box = new THREE.CylinderGeometry(.5, .5, 1, 4, 1, true), limb = (a, b, r, c, leg) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(); q.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); m4.compose(A.add(B).multiplyScalar(.5), q, new THREE.Vector3(r, l, r)); put(box, m4, c, leg); };
  for (let j = 1; j <= 7; j++) for (const s of [-1, 1]) limb([SEGS[j].x, .13, s * .2], [SEGS[j].x, .0, s * .36 * SEGS[j].w], .042, 0xb7a58a, [1, j * .17 * TAU + (s > 0 ? Math.PI : 0)]);
  for (const s of [-1, 1]) { limb([SEGS[0].x + .1, .2, s * .08], [SEGS[0].x + .25, .25, s * .2], .034, 0xa8987f); limb([SEGS[0].x + .25, .25, s * .2], [SEGS[0].x + .4, .06, s * .2], .026, 0xa8987f); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aLeg', new THREE.Float32BufferAttribute(L, 2));
  const ph = new THREE.InstancedBufferAttribute(new Float32Array(max * 2), 2); ph.setUsage(THREE.DynamicDrawUsage); g.setAttribute('aPh', ph);
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .42, metalness: 0, envMap: env, envMapIntensity: .55, side: THREE.DoubleSide });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aLeg;\nattribute vec2 aPh;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat pq = aPh.x + aLeg.y; transformed.x += aLeg.x * aPh.y * .085 * sin(pq); transformed.y += aLeg.x * aPh.y * .05 * max(0., cos(pq));'); };
  const im = new THREE.InstancedMesh(g, m, max); im.castShadow = true; im.receiveShadow = true; im.frustumCulled = false; im.count = 0; im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const pos = new THREE.Vector3(), sc = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
  im.put = (i, x, z, yaw, phase, amp, s = 1, y = 0) => { q.setFromAxisAngle(Y, yaw); pos.set(x, y, z); sc.setScalar(s); m4.compose(pos, q, sc); im.setMatrixAt(i, m4); ph.setXY(i, phase, amp); };
  im.done = n => { im.count = n; im.instanceMatrix.needsUpdate = true; ph.needsUpdate = true; };
  im.tris = P.length / 9; return im;
}
