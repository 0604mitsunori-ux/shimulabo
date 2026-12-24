// PCR法：解説の3D図解。1枚目＝1サイクルで二重らせんが2本になるしくみ／2枚目＝サイクルごとに2倍になり、ほとんどが目的の長さになる（本数はページの表と同じ 2^n と 2^n−2n）
import { THREE, figure, mat, ground } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), TAU = Math.PI * 2;
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(20261224);
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _d = V(), _c = V(), _s = V(), _k = new THREE.Color();
// たくさんの棒・玉（まとめて1つの部品として描く）
function many(s, geo, n, color, parent, o = {}) {
  const m = new THREE.InstancedMesh(geo, mat(0xffffff, { roughness: 0.45, ...o }), n); m.frustumCulled = false; for (let i = 0; i < n; i++) m.setColorAt(i, _k.set(color)); (parent || s.scene).add(m);
  return { m, color(i, c) { m.setColorAt(i, _k.set(c)); m.instanceColor.needsUpdate = true; }, hide(i) { _m.makeScale(0, 0, 0); m.setMatrixAt(i, _m); }, done() { m.instanceMatrix.needsUpdate = true; } };
}
function rods(s, n, r, color, parent, o) { const g = many(s, new THREE.CylinderGeometry(r, r, 1, 8), n, color, parent, o); g.set = (i, a, b) => { _d.subVectors(b, a); const l = _d.length(); if (l < 1e-4) return g.hide(i); _c.addVectors(a, b).multiplyScalar(0.5); _q.setFromUnitVectors(UP, _d.divideScalar(l)); _m.compose(_c, _q, _s.set(1, l, 1)); g.m.setMatrixAt(i, _m); }; return g; }
function balls(s, n, r, color, parent, o, w = 12, h = 9) { const g = many(s, new THREE.SphereGeometry(r, w, h), n, color, parent, o); g.set = (i, p, k = 1) => { _m.makeScale(k, k, k); _m.setPosition(p); g.m.setMatrixAt(i, _m); }; return g; }
// 1本の鎖（玉と棒でつなぐ）。P＝点の列、count＝いま描く数
function chain(s, n, r, color, parent, w = 12, h = 9, thin = 0.92) { const b = balls(s, n, r, color, parent, {}, w, h), l = rods(s, n, r * thin, color, parent); return { b, l, draw(P, count) { for (let i = 0; i < n; i++) { if (i < count) { b.set(i, P[i]); if (i + 1 < count) l.set(i, P[i], P[i + 1]); else l.hide(i); } else { b.hide(i); l.hide(i); } } b.done(); l.done(); } }; }
// でこぼこのかたまり（酵素・リボソーム）。奥の面はこく、手前の面はうすく
function blob(s, color, sc, { front = 0.2, back = 0.62, bump = 0.1, seed = 1, parent } = {}) {
  const g = new THREE.Group(), geo = new THREE.SphereGeometry(1, 36, 24), p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), r = 1 + bump * (Math.sin(3.1 * x + seed) * Math.cos(2.7 * y - seed) + 0.7 * Math.sin(4.3 * z + 2 * x + seed * 2)); p.setXYZ(i, x * r * sc[0], y * r * sc[1], z * r * sc[2]); } geo.computeVertexNormals();
  if (back) g.add(new THREE.Mesh(geo, mat(color, { side: THREE.BackSide, transparent: back < 1, opacity: back, depthWrite: false }))); const f = new THREE.Mesh(geo, mat(color, { transparent: front < 1, opacity: front, depthWrite: front >= 1, roughness: 0.35 })); f.renderOrder = 3; g.add(f); g.front = f; (parent || s.scene).add(g); return g;
}

// ---- 1枚目：1サイクルで1本が2本になる ----
figure('fig3d-1', {
  bg: 0xeaf0f3, fog: [13, 30], fov: 30, shadows: false, hemi: 1.75, sunI: 2.1, swing: 0.1, phMin: -0.1,
  cam: { tgt: [0, 0, 0], dist: 10.6, th: -0.25, ph: 0.14 }, auto: 7,
  steps: [
    { b: '①熱変性', note: '約95℃に熱すると、塩基どうしの手（水素結合）がはなれ、2本の鎖に分かれます。鎖そのものは切れません。', cam: { tgt: [0, 0, 0], dist: 11, th: -0.16, ph: 0.12 }, sec: 7.5 },
    { b: '②結合', note: 'アニーリング：温度を約50〜65℃に下げると、2種類のプライマーが、黄色い所の両はしに1つずつくっつきます。', cam: { tgt: [0, 0, 0], dist: 11, th: -0.02, ph: 0.1 }, sec: 6 },
    { b: '③伸長', note: '約72℃で、DNAポリメラーゼがプライマーの先（3′端）から新しい鎖をのばします。上の鎖では左へ、下の鎖では右へ。向きが逆です。', cam: { tgt: [0, 0, 0], dist: 11, th: 0.02, ph: 0.1 }, sec: 9 },
    { b: '2本に', note: 'もとの鎖と新しい鎖が組になった二重らせんが2本。これをくり返すと、1回ごとに2倍になります。', cam: { tgt: [0, 0, 0], dist: 12.8, th: 0.26, ph: 0.2 }, sec: 6 },
  ],
  build(s) {
    const N = 52, D = 0.2, R = 0.56, YC = 1.4, X = i => (i - (N - 1) / 2) * D, W = TAU / 10.5, OFF = 2.5, A0 = 14, A1 = 37, PL = 6;       // A0〜A1＝増やしたい領域、PL＝プライマーの長さ（模式）
    const mk = () => Array.from({ length: N }, () => V()), T = mk(), B = mk(), NT = mk(), NB = mk(), a = V(), b = V(), c = V();
    const navy = 0x2b4a80, org = 0xf5872e, inR = i => i >= A0 && i <= A1, base = i => inR(i) ? 0xf6c62f : 0xa9bccb;
    const cT = chain(s, N, 0.115, navy), cB = chain(s, N, 0.115, navy), nT = chain(s, N, 0.12, org), nB = chain(s, N, 0.12, org), rT = rods(s, N, 0.055, 0xffffff), rB = rods(s, N, 0.055, 0xffffff), rNT = rods(s, N, 0.055, 0xffffff), rNB = rods(s, N, 0.055, 0xffffff);
    for (let i = 0; i < N; i++) { for (const r of [rT, rB, rNT, rNB]) r.color(i, base(i)); if (i >= A0 && i < A0 + PL) { nB.b.color(i, 0x2f9e57); nB.l.color(i, 0x2f9e57); } if (i > A1 - PL && i <= A1) { nT.b.color(i, 0x8d5bd6); nT.l.color(i, 0x8d5bd6); } }
    const p1 = blob(s, 0x2aa79b, [0.72, 0.82, 0.72], { front: 0.42, back: 0.6, seed: 2 }), p2 = blob(s, 0x2aa79b, [0.72, 0.82, 0.72], { front: 0.42, back: 0.6, seed: 4 });
    // 増やしたい領域のめじるし（うすい黄色の筒）
    const band = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 0.95, (A1 - A0 + 1) * D, 40, 1, true), mat(0xffd84a, { transparent: true, opacity: 0.2, side: THREE.DoubleSide, depthWrite: false })); band.rotation.z = Math.PI / 2; s.scene.add(band);
    const L0 = s.label('増やしたい領域', [0, 1.15, 0], { acc: true }), LK = s.label('', [0, 2.75, 0], { acc: true }), LF = s.label('プライマーF', [0, 0, 0]), LR = s.label('プライマーR', [0, 0, 0]), LP = s.label('DNAポリメラーゼ', [0, 0, 0]), LO = s.label('もとの鎖', [0, 0, 0]), LN = s.label('新しい鎖', [0, 0, 0]), LO2 = s.label('もとの鎖', [0, 0, 0]);
    const BG = [0xeaf0f3, 0xfbe3d6, 0xdfebf7, 0xf7efd8, 0xeaf0f3].map(x => new THREE.Color(x));
    // 二重らせんのときの場所と、1本に分かれてのびているときの場所を h（0〜1）でつなぐ
    const pos = (o, i, yc, side, h, t, ph = 0) => { const th = i * W + ph + (side > 0 ? 0 : OFF); const w = 0.09 * Math.sin(i * 0.33 + t * 1.3 + side + yc); return o.set(X(i), yc + lerp(side * 0.5 + w, R * Math.cos(th), h), lerp(0.12 * Math.sin(i * 0.27 + t + yc), R * Math.sin(th), h)); };
    return (t, dt) => {
      const k = s.step + 1, st = k === 1 ? s.st - 1.3 : s.st; s.scene.background.lerp(BG[k === 1 && st < 0 ? 0 : k], Math.min(1, dt * 2.5)); s.scene.fog.color.copy(s.scene.background);
      const dock = k < 2 ? 0 : k === 2 ? sm(0.4, 2.4, st) : 1, u = k === 3 ? st % 11 : 0, ext = k < 3 ? 0 : k === 3 ? clamp((u - 0.7) * 6.4, 0, N) : N;
      const f = A0 + PL - 1 + ext, g = A1 - PL + 1 - ext;                                    // f＝下の新しい鎖の先（右へ）、g＝上の新しい鎖の先（左へ）
      for (let i = 0; i < N; i++) {
        const mel = k === 0 ? 0 : k === 1 ? sm(0, 1.1, st - 0.3 - 1.3 * (1 - Math.abs(i - 25.5) / 25.5)) : 1;
        const hB = k < 3 ? 0 : sm(2.5, 6.5, f - i) * sm(-3, 1, i - A0), hT = k < 3 ? 0 : sm(2.5, 6.5, i - g) * sm(-3, 1, A1 - i);
        pos(T[i], i, YC, 1, hT, t); pos(B[i], i, -YC, -1, hB, t);
        if (mel < 1) { const th = i * W; a.set(X(i), R * Math.cos(th), R * Math.sin(th)); T[i].lerp(a, 1 - mel); a.set(X(i), R * Math.cos(th + OFF), R * Math.sin(th + OFF)); B[i].lerp(a, 1 - mel); }
        pos(NT[i], i, YC, -1, hT, t); pos(NB[i], i, -YC, 1, hB, t);
        const onT = k >= 3 ? i <= A1 && i >= g : dock > 0.98 && i <= A1 && i > A1 - PL, onB = k >= 3 ? i >= A0 && i <= f : dock > 0.98 && i >= A0 && i < A0 + PL;
        a.addVectors(T[i], B[i]).multiplyScalar(0.5); b.copy(T[i]); b.y -= 0.36; if (onT) { c.addVectors(T[i], NT[i]).multiplyScalar(0.5); b.copy(c); } else b.lerp(a, 1 - mel); rT.set(i, T[i], b);
        b.copy(B[i]); b.y += 0.36; if (onB) { c.addVectors(B[i], NB[i]).multiplyScalar(0.5); b.copy(c); } else b.lerp(a, 1 - mel); rB.set(i, B[i], b);
        // 新しい鎖（プライマーをふくむ）。プライマーは遠くからただよってきて結合する
        const pT = i <= A1 && i > A1 - PL, pB = i >= A0 && i < A0 + PL, away = 1 - dock;
        if (k === 2) { if (pT) { NT[i].x += away * 2.6; NT[i].y -= away * 0.9; NT[i].z += away * 2.0 + away * 0.3 * Math.sin(i + t * 2); } if (pB) { NB[i].x -= away * 2.6; NB[i].y += away * 0.9; NB[i].z += away * 2.0 + away * 0.3 * Math.sin(i + t * 2); } }
        const sT = k >= 2 && (pT || onT), sB = k >= 2 && (pB || onB);
        const put = (ch, rr, P, ok, dir) => { if (!ok) { ch.b.hide(i); ch.l.hide(i); rr.hide(i); P.ok = P.ok || []; P.ok[i] = 0; return; } P.ok = P.ok || []; P.ok[i] = 1; ch.b.set(i, P[i]); b.copy(P[i]); b.y += dir * 0.36; const o = dir > 0 ? T : B; if (dir > 0 ? onT : onB) b.addVectors(P[i], o[i]).multiplyScalar(0.5); rr.set(i, P[i], b); };
        put(nT, rNT, NT, sT, 1); put(nB, rNB, NB, sB, -1);
      }
      for (const [ch, P] of [[nT, NT], [nB, NB]]) { for (let i = 0; i < N; i++) if (P.ok[i] && i + 1 < N && P.ok[i + 1]) ch.l.set(i, P[i], P[i + 1]); else ch.l.hide(i); ch.b.done(); ch.l.done(); }
      cT.draw(T, N); cB.draw(B, N); for (const r of [rT, rB, rNT, rNB]) r.done();
      const go = k === 3 ? sm(0, 0.6, u) : 0, end = k === 3 ? 1 - sm(0, 0.8, Math.max(u - 6.2, 0)) : 0, F = Math.min(N - 1, f), Gg = Math.max(0, g), z = go * end;
      p1.visible = p2.visible = z > 0.02; p1.scale.setScalar(Math.max(0.01, z)); p2.scale.setScalar(Math.max(0.01, z)); p1.position.set(X(F) - 0.1, -YC, 0); p2.position.set(X(Gg) + 0.1, YC, 0); p1.rotation.x = t * 1.2; p2.rotation.x = -t * 1.2;
      band.visible = k === 1 && st < 0.3; band.material.opacity = 0.16 + 0.05 * Math.sin(t * 2.5);
      L0.show = k === 1 && st < 0.3; LK.show = k < 4 && st > 0; LK.set(['', '約95℃', '約50〜65℃', '約72℃', ''][k]); LF.show = LR.show = k === 2; LF.at(X(A0 + 2) - (1 - dock) * 2.6, -YC + 0.75, 0.4); LR.at(X(A1 - 2) + (1 - dock) * 2.4, YC - 1.15, 0.4);
      LP.show = k === 3 && z > 0.3; LP.at(X(F) - 0.4, -YC + 0.95, 0.3); LN.show = k === 4 || (k === 3 && u > 2.6); LO.show = LO2.show = k === 4; LN.at(k === 4 ? 0 : 0.7, k === 4 ? 0.35 : -YC - 1.15, 0.3); LO.at(X(46), YC + 0.75, 0); LO2.at(X(5), -YC - 1.15, 0);
      if (k === 1) { LO.show = LO2.show = st > 2; LO.at(0, YC + 0.75, 0); LO2.at(0, -YC - 1.0, 0); }
    };
  },
});

// ---- 2枚目：サイクルごとに2倍 ----
figure('fig3d-2', {
  bg: 0xdfeee9, fog: [20, 46], fov: 30, shadows: false, hemi: 1.7, sunI: 2.4, swing: 0.2, phMin: 0.1,
  cam: { tgt: [0, 0.55, 0], dist: 7.5, th: 0.4, ph: 0.55 },
  ctl: [{ id: 'n', label: 'くり返した回数', min: 0, max: 10, step: 1, val: 5, fmt: v => v + 'サイクル' }],
  build(s) {
    ground(s, { r: 7.4, color: 0xf4faf7, edge: 0xb9d6cb });
    // 小さな二重らせん1本（軽い形）
    const hel = (h, turn, S) => { const P = [], I = []; const Q = 4, r = 0.1, w = 0.045; for (const o of [0, 2.5]) { const b0 = P.length / 3; for (let i = 0; i <= S; i++) { const th = i / S * TAU * turn + o, cx = r * Math.cos(th), cz = -r * Math.sin(th), y = i / S * h; for (let q = 0; q < Q; q++) { const al = q / Q * TAU, rr = r + w * Math.cos(al); P.push(rr * Math.cos(th), y + w * Math.sin(al) * 1.5, -rr * Math.sin(th)); } if (i < S) for (let q = 0; q < Q; q++) { const m = b0 + i * Q + q, n = b0 + i * Q + (q + 1) % Q; I.push(m, m + Q, n, n, m + Q, n + Q); } } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g; };
    const LONG = 20, MAX = 1024, slot = j => { const r = 0.205 * Math.sqrt(j + 0.5), a = j * 2.39996; return [r * Math.cos(a), r * Math.sin(a)]; }, C = new THREE.Color();
    const mL = new THREE.InstancedMesh(hel(1.75, 1.75, 24), mat(0xffffff, { roughness: 0.45, side: THREE.DoubleSide }), LONG), mS = new THREE.InstancedMesh(hel(0.95, 1, 8), mat(0xffffff, { roughness: 0.45, side: THREE.DoubleSide }), MAX - LONG); for (const m of [mL, mS]) { m.frustumCulled = false; s.scene.add(m); }
    for (let i = 0; i < LONG; i++) mL.setColorAt(i, C.set(i ? 0x35589a : 0x233f73)); for (let i = 0; i < MAX - LONG; i++) mS.setColorAt(i, C.setHSL(0.38 + 0.05 * rnd(), 0.6, 0.33 + 0.1 * rnd()));
    const kL = new Float32Array(LONG), kS = new Float32Array(MAX - LONG), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = V(), P = V();
    const L1 = s.label('', [0, 0, 0], { acc: true }), L2 = s.label('', [0, 0, 0]); let nL = 0, nS = 0, wait = 0;
    const set = n => { const all = 2 ** n; nL = n ? 2 * n : 1; nS = n ? all - 2 * n : 0; const r = 0.205 * Math.sqrt(LONG * (nS > 0 ? 1 : 0.4) + nS) + 0.25, h = nS > 200 ? 0.2 : 0.8; s.setCam({ dist: 3.6 + r * 2.4, tgt: [0, h, 0], ph: 0.5 + r * 0.02 }); L1.set('二本鎖DNA ' + all.toLocaleString() + '本'); L2.set('そのうち目的の長さ ' + nS.toLocaleString() + '本'); L1.at(0, r < 1 ? 1.8 : 2.15 + Math.max(0, r - 2) * 0.25, 0); L2.at(0, 0.02, r + 0.25); wait = 0; };
    s.onCtl = (id, v) => set(v); set(5);
    return (t, dt) => {
      wait += dt; const d = Math.max(dt, 0.001);
      for (let i = 0; i < LONG; i++) { kL[i] += ((i < nL ? 1 : 0) - kL[i]) * Math.min(1, d * 7); const [x, z] = slot(i); Q.setFromAxisAngle(UP, i * 1.7 + t * 0.35); M.compose(P.set(x, 0.02, z), Q, S.setScalar(Math.max(0.0001, kL[i]))); mL.setMatrixAt(i, M); }
      for (let i = 0; i < MAX - LONG; i++) { const on = i < nS && wait > i / (MAX - LONG) * 0.9; if (on || i >= nS) kS[i] += ((on ? 1 : 0) - kS[i]) * Math.min(1, d * 7); const [x, z] = slot(i + LONG); Q.setFromAxisAngle(UP, i * 1.7 + t * 0.35); M.compose(P.set(x, 0.02, z), Q, S.setScalar(Math.max(0.0001, kS[i]))); mS.setMatrixAt(i, M); }
      mL.instanceMatrix.needsUpdate = mS.instanceMatrix.needsUpdate = true;
    };
  },
});
