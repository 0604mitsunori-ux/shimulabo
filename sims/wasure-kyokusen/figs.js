// 忘却曲線：解説の3D図解。覚えている量＝坂の高さ。復習なしはエビングハウスの式 1.84/((log10 分)^1.25+1.84)（1か月後 約2割＝ページの値）
// 復習ありの坂は、ページの目安（1か月後 約9割）に合わせた模式
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const DAY = 31, X = d => Math.cbrt(d / DAY), W = 7.2, H = 3.1, wx = u => (u - 0.5) * W;                              // 横＝時間（はじめのほうを広げる）、縦＝覚えている量
const eb = u => { const m = Math.max(1.05, u * u * u * DAY * 1440); return Math.min(1, 1.84 / (Math.pow(Math.log10(m), 1.25) + 1.84)); };
const D1 = X(1), D7 = X(7), D30 = X(27), seg = (u, a, b, y0, y1) => y0 - (y0 - y1) * Math.pow(clamp((u - a) / (b - a)), 0.6);
const F = [eb, u => u < D1 ? eb(u) : seg(u, D1, 1, 0.96, 0.44), u => u < D1 ? eb(u) : u < D7 ? seg(u, D1, D7, 0.96, 0.62) : u < D30 ? seg(u, D7, D30, 0.96, 0.78) : seg(u, D30, 1, 0.96, 0.9)];
const REV = [[], [D1], [D1, D7, D30]], COL = [0xd9694f, 0xe6a93c, 0x3f9d74], ZL = [-1.25, 0, 1.25];
figure('fig3d-1', {
  bg: 0xe9eff1, size: 6, fov: 30, hemi: 1.7, sunI: 2.1, swing: 0.08, phMin: 0,
  cam: { tgt: [0, 1.15, 0], dist: 11.6, th: 0.28, ph: 0.3 }, auto: 8,
  steps: [
    { b: '復習なし', note: '坂の高さ＝覚えている量。復習しないと、はじめに急に忘れ、1ヶ月後は約2割しか残りません。', cam: { tgt: [-0.1, 1.2, -0.9], dist: 12.4, th: 0.1, ph: 0.24 } },
    { b: '1回復習', note: '翌日に復習すると、玉は上にもどります。そのあとの坂は、1回目よりゆるやかです。', cam: { tgt: [-0.1, 1.3, -0.4], dist: 12.2, th: 0.16, ph: 0.28 } },
    { b: '3回復習', note: '翌日・1週間後・1ヶ月後に復習。復習するたびに坂がゆるやかになり、約9割が残ります。', cam: { tgt: [-0.1, 1.3, 0.2], dist: 12.2, th: 0.16, ph: 0.3 }, sec: 11 },
    { b: '見くらべ', note: '1ヶ月後の高さをくらべた所。同じように覚えても、復習のしかたで残る量がこれだけ変わります。', cam: { tgt: [0.6, 1.1, 0], dist: 12.8, th: 0.85, ph: 0.36 } },
  ],
  build(s) {
    const top = add(s, new THREE.BoxGeometry(W + 1.3, 0.24, 4.9), 0xd3dde1, [0, -0.12, 0.05]); top.castShadow = false;
    const S = 150, lanes = F.map((fn, L) => {
      const pos = [], idx = [], U = []; for (let i = 0; i <= S; i++) U.push(i / S); for (const d of REV[L]) U.push(d - 1e-5, d + 1e-5); for (let i = 1; i < 14; i++) U.push(i / S / 14 * 6); U.sort((a, b) => a - b);
      const th = 0.44, n = U.length; for (const u of U) { const x = wx(u), y = fn(u) * H; pos.push(x, 0, th, x, y, th, x, y, th, x, y, -th, x, y, -th, x, 0, -th); }
      for (let i = 0; i < n - 1; i++) { const a = i * 6, b = a + 6; for (const q of [0, 2, 4]) idx.push(a + q, b + q, a + q + 1, a + q + 1, b + q, b + q + 1); }
      const g0 = new THREE.BufferGeometry(); g0.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g0.setIndex(idx); g0.computeVertexNormals();
      const m = mat(COL[L], { roughness: 0.6, transparent: true, side: THREE.DoubleSide }), o = new THREE.Mesh(g0, m); o.position.z = ZL[L]; o.castShadow = o.receiveShadow = true; s.scene.add(o);
      const caps = [0, 1].map(e => { const h = fn(e) * H, c = add(s, new THREE.PlaneGeometry(th * 2, h), m, [wx(e), h / 2, ZL[L]]); c.rotation.y = (e ? 1 : -1) * Math.PI / 2; return c; });
      const ball = add(s, new THREE.SphereGeometry(0.2, 30, 22), mat(0xffffff, { roughness: 0.25 }), [0, 0, ZL[L]]), end = add(s, new THREE.CylinderGeometry(0.05, 0.05, 1, 10), 0x6d7c85, [wx(1) + 0.45, 0, ZL[L]]); end.visible = false;
      return { o, m, caps, ball, U, n, idx: g0, fn, op: 0 };
    });
    // 復習した日：本を開いて、玉を上にもどす
    const book = new THREE.Group(); s.scene.add(book); for (const q of [-1, 1]) { const c = add(s, new THREE.BoxGeometry(0.44, 0.05, 0.58), 0x2c6b86, [q * 0.21, 0, 0], book); c.rotation.z = q * 0.3; const p = add(s, new THREE.BoxGeometry(0.4, 0.07, 0.52), 0xffffff, [q * 0.2, 0.05, 0], book); p.rotation.z = q * 0.3; } book.rotation.x = 0.45;
    // 日にちの線
    for (const d of [D1, D7, D30]) { const l = add(s, new THREE.BoxGeometry(0.035, 0.02, 4.7), 0x8fa1ab, [wx(d), 0.012, 0.05]); l.castShadow = false; }
    s.label('覚えた日', [wx(0), -0.15, 2.45]); s.label('翌日', [wx(D1), -0.15, 2.45]); s.label('1週間', [wx(D7), -0.15, 2.45]); s.label('1ヶ月', [wx(D30) + 0.1, -0.15, 2.45]);
    const E0 = s.label('約2割', [0, 0, 0], { acc: true }), E2 = s.label('約9割', [0, 0, 0], { acc: true }), RL = s.label('復習！', [0, 0, 0], { acc: true, pri: 2 });
    let u = 0, hold = 0, ri = 0, by = 1; s.onStep = () => { u = 0; hold = 0.5; ri = 0; by = 1; };
    return (t, dt) => {
      const k = s.step, act = k === 3 ? -1 : k, e = Math.min(1, dt * 4);
      lanes.forEach((q, L) => { const want = k === 3 || L === k ? 1 : L < k ? 0.3 : 0; q.op += (want - q.op) * e; q.m.opacity = q.op; q.m.depthWrite = q.op > 0.9; const vis = q.op > 0.02; q.o.visible = vis; q.o.castShadow = q.o.receiveShadow = q.op > 0.6; q.ball.visible = k === 3 || L === act; const n = L === act ? q.U.findIndex(v => v > u) : q.n; q.idx.setDrawRange(0, Math.max(0, (n < 0 ? q.n : n) - 1) * 18); q.caps.forEach((c, i) => { c.visible = vis && (i === 0 || n === q.n || n < 0 || u >= 1); c.castShadow = q.op > 0.6; }); if (k === 3) q.ball.position.set(wx(1) - 0.2, q.fn(1) * H + 0.2, ZL[L]); });
      if (act >= 0) {
        const q = lanes[act], rv = REV[act]; if (hold > 0) hold -= dt; else if (ri < rv.length && u >= rv[ri] - 1e-4) { by += dt * 2.6; if (by >= 0.96) { ri++; hold = 0.35; u += 2e-4; } } else { u = Math.min(1, u + dt * (u < 0.3 ? 0.17 : 0.22)); by = q.fn(ri < rv.length ? Math.min(u, rv[ri] - 2e-5) : u); }
        q.ball.position.set(wx(u), by * H + 0.2, ZL[act]); q.ball.rotation.z = -u * W / 0.2; const on = ri < rv.length && u >= rv[ri] - 1e-4 && hold <= 0 || (hold > 0 && u > 0.1); RL.show = book.visible = on && act > 0; if (on) { book.position.set(wx(u) + 0.12, by * H + 0.85, ZL[act]); RL.at(wx(u) + 0.12, by * H + 1.2, ZL[act]); }
      } else RL.show = book.visible = false;
      E0.show = k === 3 || (k === 0 && u >= 0.98); E0.at(wx(1) - 0.25, F[0](1) * H + 0.5, ZL[0]); E2.show = k === 3 || (k === 2 && u >= 0.98); E2.at(wx(1) - 0.25, 0.9 * H + 0.5, ZL[2]);
    };
  },
});
