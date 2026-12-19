import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst, sprite, popS } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, DEG = PI / 180;
const v = createView($('view'), {
  views: { persp: { tgt: [2.5, 0, 0], dist: 27, th: 0.25, ph: 0.8 }, top: { tgt: [2.5, 0, 0], dist: 27, th: 0, ph: 1.45 }, car: { tgt: [-2, 0.5, 0], dist: 16, th: 0.9, ph: 0.4 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 6, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const CX = -2, COL = [0xe2574c, 0xf0a23c, 0xf5c84c, 0x3f9d5a, 0x3f8fd8, 0x7b61c9, 0xd45c9c, 0x2c6b86, 0x8a6d3b, 0x5aa9a3];
const W = (x, y, h = 0) => new THREE.Vector3(CX + x, h, -y);
const G = new THREE.Group(); scene.add(G);
// 集める場所
const HX = 8.2, plate = new THREE.Mesh(new THREE.CylinderGeometry(2.1, 2.1, 0.08, 64), mat(0xffffff)); plate.position.set(HX, 0.02, 0); plate.receiveShadow = true; scene.add(plate);
v.label('外角を集める場所', [HX, 0.3, 2.9], { sub: true });
// 車（頂点で向きを変える）
const car = new THREE.Group(); { const b = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.3, 0.5), mat(0x2c6b86)); b.position.y = 0.3; b.castShadow = true; const c = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.25, 0.44), mat(0xbfe0ee)); c.position.set(-0.08, 0.55, 0); const n = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.36, 12), mat(0xd6352b)); n.rotation.z = -PI / 2; n.position.set(0.62, 0.3, 0); car.add(b, c, n);
  [[0.28, 0.27], [0.28, -0.27], [-0.28, 0.27], [-0.28, -0.27]].forEach(([x, z]) => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 0.08, 14), mat(0x22262b)); w.rotation.x = PI / 2; w.position.set(x, 0.14, z); car.add(w); }); }
scene.add(car);
let P = [], head = [], ext = [], wedges = [], got = 0, seed = 1;
const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
function wedge(a0, len, color, r = 1.7) { const m = new THREE.Mesh(new THREE.CircleGeometry(r, 40, a0, Math.max(0.001, len)), new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, roughness: 0.7 })); m.rotation.x = -PI / 2; return m; }
function build() {
  A.stop(); while (G.children.length) G.remove(G.children[0]); wedges = []; got = 0;
  const n = +$('n').value, reg = $('reg').checked, R = 4.6, ang = [];
  for (let i = 0; i < n; i++) ang.push(reg ? i * 2 * PI / n : (i + 0.15 + rnd() * 0.7) * 2 * PI / n);
  const rot = -PI / 2 - PI / n;
  P = ang.map(a => [R * Math.cos(a + rot), R * Math.sin(a + rot)]);
  head = P.map((p, i) => { const q = P[(i + 1) % n]; return Math.atan2(q[1] - p[1], q[0] - p[0]); });   // 辺 i（P_i → P_i+1）の向き
  ext = P.map((p, i) => { let d = head[i] - head[(i + n - 1) % n]; while (d < 0) d += 2 * PI; return d; });   // 頂点 i での外角
  const sh = new THREE.Shape(); P.forEach((p, i) => i ? sh.lineTo(p[0], p[1]) : sh.moveTo(p[0], p[1]));
  const poly = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.12, bevelEnabled: false }), mat(0xcfe3d4)); poly.rotation.x = -PI / 2; poly.position.set(CX, 0, 0); poly.receiveShadow = true; G.add(poly);
  G.add(line(P.map(p => W(p[0], p[1], 0.14)), 0x22262b, { loop: true }));
  P.forEach((p, i) => { const q = P[(i + n - 1) % n], d = Math.hypot(p[0] - q[0], p[1] - q[1]), ux = (p[0] - q[0]) / d, uy = (p[1] - q[1]) / d;   // 辺をのばした点線
    G.add(line([W(p[0], p[1], 0.14), W(p[0] + ux * 2.1, p[1] + uy * 2.1, 0.14)], 0x6b7280, { dashed: true }));
    const s = sprite(Math.round(ext[i] / DEG) + '°', { size: 0.6, color: '#22262b', bg: 'rgba(255,255,255,.85)' }); const mid = head[(i + n - 1) % n] + ext[i] / 2; s.position.copy(W(p[0] + Math.cos(mid) * 2.5, p[1] + Math.sin(mid) * 2.5, 0.6)); s.visible = false; G.add(s);
    const w = wedge(head[(i + n - 1) % n], 0.001, COL[i % COL.length]); w.position.copy(W(p[0], p[1], 0.16)); w.visible = false; G.add(w); wedges.push({ w, s, a0: head[(i + n - 1) % n], len: ext[i], color: COL[i % COL.length], home: W(p[0], p[1], 0.16) });
  });
  place(0, 0, 0); info();
}
function place(i, along, turn) {   // 辺 i の上を along(0〜1) だけ進んだ所。turn は次の頂点で回った割合
  const n = P.length, p = P[i], q = P[(i + 1) % n], x = p[0] + (q[0] - p[0]) * along, y = p[1] + (q[1] - p[1]) * along, a = head[i] + ext[(i + 1) % n] * turn;
  car.position.copy(W(x, y, 0.14)); car.rotation.y = a;
}
function setWedge(o, len) { o.w.geometry.dispose(); o.w.geometry = new THREE.CircleGeometry(1.7, 40, o.a0, Math.max(0.001, len)); }
function info() {
  const n = P.length, sum = wedges.slice(0, got).reduce((s, o) => s + o.len, 0) / DEG;
  $('nL').textContent = n + '角形'; $('big').textContent = Math.round(sum) + '°'; $('sub').textContent = got >= n ? n + '角形の外角を全部集めると、ちょうど 360°（1回転）' : '集めた外角：' + got + ' / ' + n + ' こ';
  $('sN').textContent = '180° × (' + n + ' − 2) ＝ ' + 180 * (n - 2) + '°'; $('sG').textContent = '360°（何角形でも同じ）'; $('sR').textContent = '360° ÷ ' + n + ' ＝ ' + Math.round(3600 / n) / 10 + '°';
  $('resNote').innerHTML = '<strong>多角形の外角の和は、何角形でも 360° です。</strong><br>車が多角形のまわりを1周すると、頂点ごとに外角の分だけ向きを変え、もとの向きにもどります。向きを変えた角度を全部合わせると、ちょうど1回転（360°）です。<br>'
    + '式で確かめると、1つの頂点で「内角＋外角＝180°」なので、' + n + '角形では 180° × ' + n + ' ＝ ' + 180 * n + '°。ここから内角の和 ' + 180 * (n - 2) + '° をひくと、' + 180 * n + '° − ' + 180 * (n - 2) + '° ＝ <b>360°</b> です。<br>'
    + '正' + n + '角形なら、1つの外角は 360° ÷ ' + n + ' ＝ ' + Math.round(3600 / n) / 10 + '°、1つの内角は ' + Math.round((180 - 360 / n) * 10) / 10 + '° です。<br><span style="font-size:12.5px">※ 外角は、1つの辺と、となりの辺をのばした線（点線）のあいだの角です。へこんだ所のない多角形（凸多角形）で考えています。</span>';
  window.SHARE = n + '角形の外角を集めると、ぴったり360°🚗\n車で1周して、外角の和を3Dで確かめる👇';
}
function play() {
  build(); const n = P.length, steps = [];
  for (let i = 0; i < n; i++) {
    const nx = (i + 1) % n, o = wedges[nx], len = Math.hypot(P[nx][0] - P[i][0], P[nx][1] - P[i][1]);
    steps.push([0.25 + len * 0.13, k => place(i, k, 0), { e: ease.io }]);
    steps.push([0.55, k => { place(i, 1, k); o.w.visible = true; setWedge(o, o.len * k); }, { e: ease.io, done: () => { popS(A, o.s, 0.3); const from = o.home.clone(), to = new THREE.Vector3(HX, 0.1, 0);
      A.run(0.9, k => { o.w.position.lerpVectors(from, to, k); o.w.position.y += Math.sin(k * PI) * 2; }, { e: ease.io, delay: 0.15, done: () => { got++; info(); if (got === n) burst(v, [HX, 0.5, 0], { n: 70 }); } }); } }]);
  }
  A.seq(steps);
}
$('n').addEventListener('input', () => { build(); }); $('reg').addEventListener('change', build);
$('shapeBtn').addEventListener('click', () => { $('reg').checked = false; seed = Math.floor(Math.random() * 1e6) + 1; build(); });
$('playBtn').addEventListener('click', play);
build(); A.wait(0.6, play);
