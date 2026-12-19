import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, trail, burst, sprite, popS } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 4, -2], dist: 34, th: 0.3, ph: 0.35 }, side: { tgt: [-1, 3.5, 0], dist: 30, th: 0, ph: 0.05 }, graph: { tgt: [2, 6, -6], dist: 24, th: 0, ph: 0.05 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 8, maxDist: 80,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const LEN = 16, X0 = -9, GX = -6, GZ = -6, GW = 12, GH = 10;
const ramp = new THREE.Group(), marks = new THREE.Group(), Gr = new THREE.Group(); scene.add(ramp, marks, Gr);
const ball = new THREE.Mesh(new THREE.SphereGeometry(0.45, 28, 20), new THREE.MeshStandardMaterial({ color: 0xe2574c, roughness: 0.4 })); ball.castShadow = true; scene.add(ball);
const stripe = new THREE.Mesh(new THREE.TorusGeometry(0.45, 0.05, 8, 28), mat(0xffffff)); ball.add(stripe);
const board = new THREE.Mesh(new THREE.BoxGeometry(GW + 2.6, GH + 2.4, 0.15), mat(0xffffff)); board.position.set(GX + GW / 2 - 0.2, GH / 2 + 0.6, GZ - 0.1); scene.add(board);
const curveAll = line([[0, 0, 0], [0, 0, 0]], 0xc9ced4), graphL = trail(0x2c6b86, 500), dotG = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12), mat(0xb3261e)), sec = line([[0, 0, 0], [0, 0, 0]], 0xd6352b); scene.add(curveAll, graphL, dotG, sec);
v.label('x（秒）', [GX + GW + 0.7, 1.2, GZ], { sub: true }); v.label('y（m）', [GX, GH + 1.6, GZ], { sub: true });
const lblB = v.label('', [0, 0, 0], { accent: true });
let a = 2, th = 0.4, lastT = -1, flagged = 0;
const r2 = n => Math.round(n * 100) / 100;
const onRamp = d => new THREE.Vector3(X0 + d * Math.cos(th), 0.3 + (LEN - d) * Math.sin(th), 0);   // d：坂の上を進んだ長さ（画面の単位。t秒で t²）
const GP = (t, y) => new THREE.Vector3(GX + t / 4 * GW, 0.9 + y / (16 * a) * (GH - 0.6), GZ);
function setup() {
  a = +$('a').value; th = Math.asin(Math.min(0.62, a / 5));
  while (ramp.children.length) ramp.remove(ramp.children[0]); while (Gr.children.length) Gr.remove(Gr.children[0]);
  const top = onRamp(0), bot = onRamp(LEN), sh = new THREE.Shape(); sh.moveTo(top.x - 0.8, top.y - 0.25); sh.lineTo(bot.x + 1, bot.y - 0.25); sh.lineTo(bot.x + 1, 0); sh.lineTo(top.x - 0.8, 0); sh.closePath();
  const body = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 2.4, bevelEnabled: false }), mat(0xcbb79a)); body.position.z = -1.2; body.castShadow = body.receiveShadow = true; ramp.add(body);
  for (let s = 0; s <= 4; s++) { const p = onRamp(s * s); ramp.add(line([[p.x, p.y - 0.2, -1.2], [p.x, p.y - 0.2, 1.2]], 0x7a5a3a)); }
  Gr.add(line([GP(0, 0), GP(4.25, 0)], 0x22262b), line([GP(0, 0), new THREE.Vector3(GX, GH + 1, GZ)], 0x22262b));
  for (let i = 0; i <= 4; i++) { const p = GP(i, 0); const s = sprite(String(i), { size: 0.45 }); s.position.set(p.x, p.y - 0.45, p.z + 0.05); Gr.add(s); if (i) { const q = GP(i, a * i * i); Gr.add(line([[p.x, p.y, p.z], [q.x, q.y, q.z]], 0xe3e6ea)); const t = sprite(String(r2(a * i * i)), { size: 0.42 }); t.position.set(GX - 0.7, q.y, q.z + 0.05); Gr.add(t); Gr.add(line([[GX, q.y, q.z], [q.x, q.y, q.z]], 0xe3e6ea)); } }
  curveAll.set(Array.from({ length: 81 }, (_, i) => GP(i / 20, a * (i / 20) ** 2)));
  reset(); draw();
}
function reset() { while (marks.children.length) marks.remove(marks.children[0]); graphL.clear(); lastT = -1; flagged = 0; }
function flag(s) { const p = onRamp(s * s), g = new THREE.Group(); const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.6, 8), mat(0x22262b)); pole.position.y = 0.8; const f = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.42, 0.04), mat([0xf5c84c, 0xf0a23c, 0xe2574c, 0x3f9d5a, 0x3f8fd8][s])); f.position.set(0.36, 1.4, 0); g.add(pole, f); g.position.set(p.x, p.y - 0.2, 1.0); marks.add(g);
  const t = sprite(s + '秒：' + r2(a * s * s) + 'm', { size: 0.55, bg: 'rgba(255,255,255,.92)' }); t.position.set(p.x, p.y + 2.1, 1.0); marks.add(t); popS(A, t, 0.3); g.scale.setScalar(0.001); A.run(0.35, k => g.scale.setScalar(Math.max(0.001, k)), { e: ease.back }); }
function draw() {
  const t = +$('t').value, d = t * t, p = onRamp(d), y = a * t * t;
  if (t < lastT) reset();
  ball.position.set(p.x - Math.sin(th) * 0.45 * 0 + 0, p.y + 0.25, 0); ball.rotation.z = -d / 0.45;
  for (let s = Math.max(0, lastT); s <= t; s += 0.02) { const q = GP(s, a * s * s); graphL.push(q.x, q.y, q.z + 0.03); }
  while (flagged <= 4 && flagged <= t + 1e-6) { flag(flagged); flagged++; }
  lastT = t; const g = GP(t, y); dotG.position.set(g.x, g.y, g.z + 0.06); lblB.set(r2(y) + ' m'); lblB.at(p.x, p.y + 1.3, 0);
  const t0 = Math.max(0, Math.floor(t - 1e-6)), t1 = Math.min(4, t0 + 1), q0 = GP(t0, a * t0 * t0), q1 = GP(t1, a * t1 * t1); sec.set([[q0.x, q0.y, q0.z + 0.04], [q1.x, q1.y, q1.z + 0.04]]);
  $('aL').textContent = 'a ＝ ' + a; $('tL').textContent = r2(t) + ' 秒後';
  $('big').textContent = r2(y); $('sub').textContent = '転がりはじめてから ' + r2(t) + ' 秒間に進んだきょり（y ＝ ' + a + 'x²）';
  $('sY').textContent = 'y ＝ ' + a + ' × ' + r2(t) + '² ＝ ' + r2(y) + ' m'; $('sV').textContent = '秒速 ' + r2(a * (t1 * t1 - t0 * t0)) + ' m（' + t0 + '〜' + t1 + ' 秒）'; $('sR').textContent = [1, 2, 3, 4].map(s => r2(a * (2 * s - 1))).join(' → ') + ' m';
  $('resNote').innerHTML = '<strong>坂を転がるボールが進むきょり y は、時間 x の2乗に比例します（y ＝ ax²）。</strong><br>'
    + '時間が2倍、3倍、4倍になると、きょりは 4倍、9倍、16倍になります（' + [1, 2, 3, 4].map(s => s + '秒で' + r2(a * s * s) + 'm').join('、') + '）。<br>'
    + '1秒ごとに進むきょりは ' + [1, 2, 3, 4].map(s => r2(a * (2 * s - 1)) + 'm').join('、') + ' と、どんどん長くなります。一次関数とちがって、<b>変化の割合が一定ではありません</b>。<br>'
    + 'グラフの赤い線分は、' + t0 + '秒から' + t1 + '秒までの変化の割合（＝その1秒間の平均の速さ、秒速 ' + r2(a * (t1 * t1 - t0 * t0)) + 'm）を表しています。<br><span style="font-size:12.5px">※ a の値は、坂のかたむきが急なほど大きくなります。画面の坂は、ちがいが分かるようにかいた模型で、まさつや空気のていこうは考えていません。旗の間かくは、どの a でも同じ比（1：3：5：7）になります。</span>';
  window.SHARE = '坂を転がるボールは、1秒・2秒・3秒で 1：4：9 のきょりを進む⚽\n関数 y＝ax² を3Dの動きで確かめる👇';
}
function play() { A.stop(); $('t').value = 0; reset(); draw(); A.run(4, k => { $('t').value = k * 4; draw(); }, { e: ease.lin, delay: 0.4, done: () => { const p = onRamp(LEN); burst(v, [p.x, 1.2, 0], { n: 50 }); } }); }
$('a').addEventListener('input', () => { A.stop(); setup(); }); $('t').addEventListener('input', () => { A.stop(); draw(); }); $('playBtn').addEventListener('click', play);
setup(); A.wait(0.7, play);
