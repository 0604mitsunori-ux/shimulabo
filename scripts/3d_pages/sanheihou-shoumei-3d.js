import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, line, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 26, th: 0.35, ph: 0.85 }, top: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 1.45 }, low: { tgt: [0, 0.5, 0], dist: 22, th: 0.8, ph: 0.3 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 7, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const G = new THREE.Group(); scene.add(G);
const L = { a2: v.label('', [0, 0, 0], { sub: true }), b2: v.label('', [0, 0, 0], { sub: true }), c2: v.label('', [0, 0, 0], { accent: true }) };
let a = 3, b = 4, s = 7, k = 0, tris = [], sqC, sqA, sqB, U = 1;
const flat = (pts, color, y) => { const sh = new THREE.Shape(); pts.forEach((p, i) => i ? sh.lineTo(p[0], p[1]) : sh.moveTo(p[0], p[1])); const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshStandardMaterial({ color, transparent: true, roughness: 0.8 })); m.rotation.x = -PI / 2; m.position.set(-s / 2, y, s / 2); G.add(m); return m; };
function build() {
  a = +$('a').value; b = +$('b').value; s = a + b; U = 11 / s; G.scale.setScalar(U);
  while (G.children.length) G.remove(G.children[0]); tris = [];
  const tray = new THREE.Mesh(new THREE.BoxGeometry(s + 0.5, 0.2, s + 0.5), mat(0x8a6d3b)); tray.position.y = -0.1; tray.receiveShadow = true; G.add(tray);
  const base = flat([[0, 0], [s, 0], [s, s], [0, s]], 0xffffff, 0.005); base.material.transparent = false;
  sqC = flat([[a, 0], [s, a], [b, s], [0, b]], 0xf5c84c, 0.02); sqA = flat([[0, 0], [a, 0], [a, a], [0, a]], 0xe2574c, 0.03); sqB = flat([[a, a], [s, a], [s, s], [a, s]], 0x3f8fd8, 0.03);
  const T = [[[0, 0], [a, 0], [0, b]], [[s, 0], [s, a], [a, 0]], [[s, s], [b, s], [s, a]], [[0, s], [0, b], [b, s]]], MV = [[0, a], [0, 0], [-b, 0], [a, -b]], COL = [0x5aa9a3, 0x7fbf8e, 0x5aa9a3, 0x7fbf8e];
  T.forEach((pts, i) => { const sh = new THREE.Shape(); pts.forEach((p, j) => j ? sh.lineTo(p[0], p[1]) : sh.moveTo(p[0], p[1])); sh.closePath();
    const m = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.3 / U, bevelEnabled: false }), mat(COL[i])); m.rotation.x = -PI / 2; m.castShadow = true; G.add(m);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(m.geometry), new THREE.LineBasicMaterial({ color: 0x22262b })); m.add(e); tris.push({ m, mv: MV[i] }); });
  G.add(line([[-s / 2, 0.06, s / 2], [s / 2, 0.06, s / 2], [s / 2, 0.06, -s / 2], [-s / 2, 0.06, -s / 2]], 0x22262b, { loop: true }));
  draw();
}
const r2 = n => Math.round(n * 100) / 100;
function draw() {
  tris.forEach((t, i) => { const kk = ease.io(clamp(k * 1.6 - i * 0.2)), lift = Math.sin(kk * PI) * (t.mv[0] || t.mv[1] ? 1.6 / U : 0); t.m.position.set(-s / 2 + t.mv[0] * kk, 0.04 + lift, s / 2 - t.mv[1] * kk); });
  sqC.material.opacity = clamp(1 - k * 1.5); sqA.material.opacity = sqB.material.opacity = clamp(k * 1.5 - 0.5);
  const c2 = a * a + b * b, c = Math.sqrt(c2), w = (x, y) => [(x - s / 2) * U, 0.9, -(y - s / 2) * U];
  L.c2.show = k < 0.35; L.a2.show = L.b2.show = k > 0.75;
  L.c2.set('c² ＝ ' + c2 + ' cm²'); L.c2.at(...w(s / 2, s / 2)); L.a2.set('a² ＝ ' + a * a + ' cm²'); L.a2.at(...w(a / 2, a / 2)); L.b2.set('b² ＝ ' + b * b + ' cm²'); L.b2.at(...w(a + b / 2, a + b / 2));
  $('aL').textContent = a + ' cm'; $('bL').textContent = b + ' cm';
  $('big').textContent = Number.isInteger(c) ? c : '√' + c2; $('sub').textContent = '直角をはさむ辺が ' + a + 'cm と ' + b + 'cm の直角三角形の、斜辺の長さ c' + (Number.isInteger(c) ? '' : '（約 ' + r2(c) + 'cm）');
  $('sA').textContent = a + '² ＋ ' + b + '² ＝ ' + a * a + ' ＋ ' + b * b + ' ＝ ' + c2; $('sC').textContent = 'c² ＝ ' + c2 + '　→　c ＝ ' + (Number.isInteger(c) ? c : '√' + c2 + ' ≒ ' + r2(c)) + ' cm'; $('sS').textContent = '(' + a + '＋' + b + ')² ＝ ' + s * s + ' cm²';
  $('resNote').innerHTML = '<strong>直角三角形の直角をはさむ2辺を a、b、斜辺を c とすると、a² ＋ b² ＝ c² が成り立ちます（三平方の定理）。</strong><br>'
    + '1辺が a＋b（' + s + 'cm）の正方形のわくの中に、同じ直角三角形が4まい入っています。<br>'
    + '・はじめのならべ方：すきまは、1辺が c の正方形（黄色）1つ。面積は <b>c²</b><br>'
    + '・ならべかえたあと：すきまは、1辺が a の正方形（赤）と、1辺が b の正方形（青）。面積は <b>a² ＋ b²</b><br>'
    + 'わくの広さも、三角形4まいの広さも変わっていないので、すきまの広さは同じです。だから c² ＝ a² ＋ b² ＝ ' + a * a + ' ＋ ' + b * b + ' ＝ <b>' + c2 + '</b> です。<br><span style="font-size:12.5px">※ 三角形は、回さずに、ずらすだけでならべかえています（1まいは動かしません）。三平方の定理の証明は、ほかにもたくさんあります。</span>';
  window.SHARE = '4まいの直角三角形をならべかえると、c²＝a²＋b² が見える📐\n三平方の定理の証明を3Dで動かして確かめる👇';
}
function go() { A.stop(); const to = k > 0.5 ? 0 : 1, from = k; A.run(3.2, kk => { k = from + (to - from) * kk; draw(); }, { e: ease.lin, done: () => { burst(v, [0, 1, 0], { n: 50 }); $('playBtn').textContent = to ? '↩️ はじめのならべ方にもどす' : '▶ ならべかえる'; } }); }
['a', 'b'].forEach(id => $(id).addEventListener('input', () => { A.stop(); k = 0; $('playBtn').textContent = '▶ ならべかえる'; build(); }));
$('playBtn').addEventListener('click', go);
build(); A.wait(1.0, go);
