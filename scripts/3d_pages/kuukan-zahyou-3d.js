import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1, 0], dist: 26, th: 0.6, ph: 0.4 }, top: { tgt: [0, 0, 0], dist: 26, th: Math.PI / 2, ph: 1.45 }, front: { tgt: [0, 1, 0], dist: 26, th: Math.PI / 2, ph: 0.03 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 8, maxDist: 70, shadows: false,
});
const { scene } = v;
// 教科書の図と同じ向き：x は手前、y は右、z は上。three の座標では (y, z, x)
const T = (x, y, z) => new THREE.Vector3(y, z, x);
const N = 6, axM = [0xd6352b, 0x3f9d5a, 0x2f7fd0];
[[N, 0, 0, 'x'], [0, N, 0, 'y'], [0, 0, N, 'z']].forEach(([x, y, z, nm], i) => {
  const a = T(-x, -y, -z), b = T(x, y, z), g = new THREE.BufferGeometry().setFromPoints([a, b]); scene.add(new THREE.Line(g, new THREE.LineBasicMaterial({ color: axM[i] })));
  const c = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.5, 12), mat(axM[i])); c.position.copy(b); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().normalize()); scene.add(c);
  v.label(nm, b.clone().multiplyScalar(1.08).toArray());
  for (let k = -5; k <= 5; k++) { if (!k) continue; const t = new THREE.Mesh(new THREE.SphereGeometry(0.05, 8, 6), mat(axM[i])); t.position.copy(T(x / N * k, y / N * k, z / N * k)); scene.add(t); }
});
v.label('O', [0.25, 0.1, 0.25]);
const grid = new THREE.GridHelper(10, 10, 0xc9c3b6, 0xdcd7cb); scene.add(grid);
const P = new THREE.Mesh(new THREE.SphereGeometry(0.22, 24, 16), mat(0x22262b)); scene.add(P);
const Hp = new THREE.Mesh(new THREE.SphereGeometry(0.12, 16, 12), mat(0x8a8f96)); scene.add(Hp);
const box = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: 0x555b63, dashSize: 0.25, gapSize: 0.15 })); scene.add(box);
const op = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xe9a23b })); scene.add(op);
const lP = v.label('', [0, 0, 0], { accent: true }), lH = v.label('', [0, 0, 0], { sub: true });
const rt = q => { const r = Math.sqrt(q); return Number.isInteger(r) ? String(r) : '√' + q + '（約' + r.toFixed(2) + '）'; };
function draw() {
  const x = +$('x').value, y = +$('y').value, z = +$('z').value;
  ['x', 'y', 'z'].forEach(k => $(k + 'L').textContent = $(k).value);
  P.position.copy(T(x, y, z)); Hp.position.copy(T(x, y, 0)); Hp.visible = z !== 0;
  const c = [[0, 0, 0], [x, 0, 0], [x, y, 0], [0, y, 0], [0, 0, z], [x, 0, z], [x, y, z], [0, y, z]].map(p => T(...p)), E = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]];
  box.geometry.dispose(); box.geometry = new THREE.BufferGeometry().setFromPoints(E.flatMap(([a, b]) => [c[a], c[b]])); box.computeLineDistances();
  op.geometry.dispose(); op.geometry = new THREE.BufferGeometry().setFromPoints([T(0, 0, 0), T(x, y, z)]);
  lP.set('P（' + x + ', ' + y + ', ' + z + '）'); lP.at(...T(x, y, z + 0.3).toArray()); lH.set('H（' + x + ', ' + y + ', 0）'); lH.at(...T(x, y, 0).toArray()); lH.show = z !== 0;
  const q = x * x + y * y + z * z;
  $('big').textContent = '（' + x + ', ' + y + ', ' + z + '）'; $('sub').textContent = '原点から、x方向に ' + x + '、y方向に ' + y + '、z方向（高さ）に ' + z + ' 進んだ点';
  $('sD').textContent = rt(q); $('sH').textContent = '（' + x + ', ' + y + ', 0）'; $('sS').textContent = '（' + x + ', ' + y + ', ' + (-z) + '）';
  $('resNote').innerHTML = '<strong>平面の座標（x, y）に、高さ z を足すと、空間の点が1つに決まる。</strong><br>点Pから xy平面に下ろした垂線の足が H（' + x + ', ' + y + ', 0）です。原点Oと点Pのきょりは、三平方の定理を2回使って OP＝√(x²＋y²＋z²)＝√(' + x * x + '＋' + y * y + '＋' + z * z + ')＝' + rt(q) + '。<br>xy平面について対称な点は z の符号だけを変えた（' + x + ', ' + y + ', ' + (-z) + '）、原点について対称な点は（' + (-x) + ', ' + (-y) + ', ' + (-z) + '）です。<br><b>小学4年では</b>、教室の中の物の位置を「（横 ' + Math.abs(x) + 'm, たて ' + Math.abs(y) + 'm, 高さ ' + Math.abs(z) + 'm）」のように、3つの数の組で表すことを学びます。';
  window.SHARE = '点P（' + x + ', ' + y + ', ' + z + '）は原点から' + rt(q) + '。空間の座標を3Dで回して見る📍👇';
}
['x', 'y', 'z'].forEach(k => $(k).addEventListener('input', draw));
draw();
