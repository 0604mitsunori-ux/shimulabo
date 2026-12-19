import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, trail, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 3, -2], dist: 30, th: 0.25, ph: 0.45 }, top: { tgt: [-5, 0, 2], dist: 22, th: 0, ph: 1.45 }, graph: { tgt: [5, 4.5, -5], dist: 22, th: 0, ph: 0.05 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 8, maxDist: 70,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 70), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 長方形（左）とグラフの板（右おく）
const OX = -9, OZ = 4, GX = 0.5, GZ = -5, GW = 11, GH = 8;
const R = new THREE.Group(), Gr = new THREE.Group(); scene.add(R, Gr);
const board = new THREE.Mesh(new THREE.BoxGeometry(GW + 2.4, GH + 2.2, 0.15), mat(0xffffff)); board.position.set(GX + GW / 2 - 0.3, GH / 2 + 0.3, GZ - 0.1); board.receiveShadow = true; scene.add(board);
const tri = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0xe2574c, side: THREE.DoubleSide, transparent: true, opacity: 0.85 })); tri.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); tri.frustumCulled = false; scene.add(tri);
const dotP = new THREE.Mesh(new THREE.SphereGeometry(0.28, 20, 14), mat(0xb3261e)); dotP.castShadow = true; scene.add(dotP);
const dotG = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), mat(0xb3261e)); scene.add(dotG);
const guideX = line([[0, 0, 0], [0, 0, 0]], 0xb3261e, { dashed: true }), guideY = line([[0, 0, 0], [0, 0, 0]], 0xb3261e, { dashed: true }), graphL = trail(0x2c6b86, 800), fullL = line([[0, 0, 0], [0, 0, 0]], 0x9aa3ad, { dashed: true });
scene.add(guideX, guideY, graphL, fullL);
const lbl = { A: v.label('A', [0, 0, 0], { sub: true }), B: v.label('B', [0, 0, 0], { sub: true }), C: v.label('C', [0, 0, 0], { sub: true }), D: v.label('D', [0, 0, 0], { sub: true }), P: v.label('P', [0, 0, 0], { accent: true }), val: v.label('', [0, 0, 0], { accent: true }) };
v.label('x（秒）', [GX + GW + 0.6, 0.5, GZ], { sub: true }); v.label('y（cm²）', [GX, GH + 1.1, GZ], { sub: true });
let w = 6, h = 4, T = 16, x = 0, lastX = -1;
const val = id => +$(id).value, r1 = n => Math.round(n * 10) / 10;
const area = t => t <= w ? h * t / 2 : t <= w + h ? w * h / 2 : h * (2 * w + h - t) / 2;
const posP = t => t <= w ? [t, 0] : t <= w + h ? [w, t - w] : [w - (t - w - h), h];
const RW = (px, py, y = 0.06) => new THREE.Vector3(OX + px, y, OZ - py);
const GP = (t, a) => new THREE.Vector3(GX + t / T * GW, 0.6 + a / (w * h / 2) * (GH - 1.4), GZ);
function setup() {
  w = val('w'); h = val('h'); T = 2 * w + h; $('t').max = T; if (+$('t').value > T) $('t').value = T;
  while (R.children.length) R.remove(R.children[0]); while (Gr.children.length) Gr.remove(Gr.children[0]);
  const rect = new THREE.Mesh(new THREE.BoxGeometry(w, 0.1, h), mat(0xffffff)); rect.position.set(OX + w / 2, 0, OZ - h / 2); rect.receiveShadow = true; R.add(rect);
  R.add(line([RW(0, 0), RW(w, 0), RW(w, h), RW(0, h)], 0x22262b, { loop: true }));
  lbl.A.at(OX - 0.4, 0.3, OZ + 0.4); lbl.B.at(OX + w + 0.4, 0.3, OZ + 0.4); lbl.C.at(OX + w + 0.4, 0.3, OZ - h - 0.3); lbl.D.at(OX - 0.4, 0.3, OZ - h - 0.3);
  // グラフの軸と目もり
  Gr.add(line([GP(0, 0), GP(T * 1.06, 0)], 0x22262b), line([GP(0, 0), new THREE.Vector3(GX, GH + 0.4, GZ)], 0x22262b));
  for (let i = 0; i <= T; i += (T > 14 ? 2 : 1)) { const p = GP(i, 0); Gr.add(line([[p.x, p.y, p.z], [p.x, p.y - 0.15, p.z]], 0x22262b)); const s = sprite(String(i), { size: 0.42 }); s.position.set(p.x, p.y - 0.42, p.z + 0.05); Gr.add(s); }
  const M = w * h / 2; [M / 2, M].forEach(a => { const p = GP(0, a); Gr.add(line([[p.x, p.y, p.z], [GX + GW, p.y, p.z]], 0xd5d9de)); const s = sprite(String(r1(a)), { size: 0.42 }); s.position.set(p.x - 0.55, p.y, p.z + 0.05); Gr.add(s); });
  [w, w + h].forEach(t => { const p = GP(t, 0); Gr.add(line([[p.x, p.y, p.z], [p.x, GH, p.z]], 0xd5d9de, { dashed: true })); });
  fullL.set([GP(0, 0), GP(w, M), GP(w + h, M), GP(T, 0)]); fullL.visible = $('full').checked;
  graphL.clear(); lastX = -1; draw();
}
function draw() {
  x = +$('t').value; const [px, py] = posP(x), a = area(x), p = RW(px, py, 0.3), g = GP(x, a);
  dotP.position.copy(p); lbl.P.at(p.x, p.y + 0.5, p.z);
  const t = tri.geometry.attributes.position, pts = [RW(0, 0, 0.08), p.clone().setY(0.08), RW(0, h, 0.08)]; pts.forEach((q, i) => t.setXYZ(i, q.x, q.y, q.z)); t.needsUpdate = true;
  if (x < lastX) { graphL.clear(); for (let s = 0; s <= x; s += 0.1) { const q = GP(s, area(s)); graphL.push(q.x, q.y, q.z + 0.03); } } else for (let s = Math.max(0, lastX); s <= x; s += 0.05) { const q = GP(s, area(s)); graphL.push(q.x, q.y, q.z + 0.03); }
  lastX = x; dotG.position.set(g.x, g.y, g.z + 0.05);
  guideX.set([[g.x, 0.6, g.z + 0.02], [g.x, g.y, g.z + 0.02]]); guideY.set([[GX, g.y, g.z + 0.02], [g.x, g.y, g.z + 0.02]]);
  lbl.val.set('(' + r1(x) + ', ' + r1(a) + ')'); lbl.val.at(g.x, g.y + 0.45, g.z);
  const seg = x <= w ? 0 : x <= w + h ? 1 : 2;
  $('wL').textContent = w + ' cm'; $('hL').textContent = h + ' cm'; $('tL').textContent = r1(x) + ' 秒後';
  $('big').textContent = r1(a); $('sub').textContent = '出発して ' + r1(x) + ' 秒後の、三角形 APD の面積（点P は辺' + ['AB', 'BC', 'CD'][seg] + 'の上）';
  const F = ['y ＝ ' + (h / 2 === 1 ? '' : r1(h / 2)) + 'x', 'y ＝ ' + r1(w * h / 2), 'y ＝ −' + (h / 2 === 1 ? '' : r1(h / 2)) + 'x ＋ ' + r1(h * (2 * w + h) / 2)], RNG = ['0 ≦ x ≦ ' + w, w + ' ≦ x ≦ ' + (w + h), (w + h) + ' ≦ x ≦ ' + T];
  $('sX').textContent = F[seg] + '（' + RNG[seg] + '）'; $('sS').textContent = ['底辺 AD ' + h + 'cm、高さ AP ' + r1(x) + 'cm', '底辺 AD ' + h + 'cm、高さ ' + w + 'cm（変わらない）', '底辺 AD ' + h + 'cm、高さ DP ' + r1(2 * w + h - x) + 'cm'][seg]; $('sM').textContent = r1(w * h / 2) + ' cm²（' + w + '〜' + (w + h) + ' 秒）';
  $('resNote').innerHTML = '<strong>点P が動く辺によって、式が変わります。グラフは、3本の線分をつないだ形になります。</strong><br>'
    + [0, 1, 2].map(i => (i === seg ? '<b>' : '') + '・辺' + ['AB', 'BC', 'CD'][i] + 'の上（' + RNG[i] + '）：' + F[i] + (i === seg ? ' ← いまここ</b>' : '')).join('<br>')
    + '<br>辺AB の上では、高さ AP が1秒に1cmずつのびるので、面積は1秒に ' + r1(h / 2) + 'cm² ずつ増えます（比例）。辺BC の上では、底辺も高さも変わらないので、面積は一定です。辺CD の上では、高さ DP がちぢむので、面積は同じ割合でへります（一次関数）。<br><span style="font-size:12.5px">※ 長方形 ABCD は AB＝' + w + 'cm、AD＝' + h + 'cm。点P は A を出発して、毎秒1cmの速さで B、C を通って D まで動きます。</span>';
  window.SHARE = '点Pが長方形の辺の上を動くと、面積のグラフは台形の形に📈\n動点の問題を3Dで動かして確かめる👇';
}
function play() { A.stop(); $('t').value = 0; lastX = -1; graphL.clear(); draw(); A.run(T * 0.55, k => { $('t').value = k * T; draw(); }, { e: ease.lin, delay: 0.3, done: () => burst(v, [GX + GW, 1.2, GZ + 0.3], { n: 40, speed: 4 }) }); }
['w', 'h'].forEach(id => $(id).addEventListener('input', () => { A.stop(); setup(); }));
$('t').addEventListener('input', () => { A.stop(); draw(); }); $('full').addEventListener('change', () => { fullL.visible = $('full').checked; });
$('playBtn').addEventListener('click', play);
setup(); A.wait(0.7, play);
