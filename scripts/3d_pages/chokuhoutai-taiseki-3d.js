import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 2, 0], dist: 26, th: 0.7, ph: 0.45 }, top: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 1.45 }, front: { tgt: [0, 3, 0], dist: 24, th: 0, ph: 0.05 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 70,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), mat(0xe9e4d8)); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
const MAX = 8 * 8 * 8, geo = new THREE.BoxGeometry(0.94, 0.94, 0.94);
const cubes = new THREE.InstancedMesh(geo, mat(0xffffff), MAX); cubes.castShadow = cubes.receiveShadow = true; scene.add(cubes);
const frame = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x22262b })); scene.add(frame);
const lA = v.label('', [0, 0, 0]), lB = v.label('', [0, 0, 0]), lC = v.label('', [0, 0, 0]);
const M = new THREE.Matrix4(), C = new THREE.Color(), COLS = [0xe9a23b, 0x4f9fd8, 0x6fb36a, 0xd9644a, 0x9a7fd1, 0xe3c33d, 0x3fb5a8, 0xc77fb0];
function draw() {
  const a = +$('a').value, b = +$('b').value, c = +$('c').value;
  $('lay').max = c; if (+$('lay').value > c || $('lay').dataset.full === '1') $('lay').value = c;
  const lay = +$('lay').value; $('lay').dataset.full = lay === c ? '1' : '0';
  let n = 0;
  for (let y = 0; y < lay; y++) for (let x = 0; x < a; x++) for (let z = 0; z < b; z++) {
    M.makeTranslation(x - a / 2 + 0.5, y + 0.5, z - b / 2 + 0.5); cubes.setMatrixAt(n, M); cubes.setColorAt(n, C.setHex(COLS[y % COLS.length])); n++;
  }
  cubes.count = n; cubes.instanceMatrix.needsUpdate = true; if (cubes.instanceColor) cubes.instanceColor.needsUpdate = true;
  frame.geometry.dispose(); frame.geometry = new THREE.EdgesGeometry(new THREE.BoxGeometry(a, c, b)); frame.position.set(0, c / 2, 0);
  lA.set('たて ' + b + 'cm'); lA.at(a / 2 + 0.6, 0.2, 0); lB.set('横 ' + a + 'cm'); lB.at(0, 0.2, b / 2 + 0.6); lC.set('高さ ' + c + 'cm'); lC.at(-a / 2 - 0.5, c / 2, b / 2 + 0.3);
  v.goal.tgt.set(0, c / 2, 0); v.goal.dist = 12 + Math.max(a, b, c) * 2.2;
  const V = a * b * c, S = 2 * (a * b + b * c + c * a);
  $('aL').textContent = a + ' cm'; $('bL').textContent = b + ' cm'; $('cL').textContent = c + ' cm'; $('layL').textContent = lay + ' だん目まで（' + a * b * lay + '個）';
  $('big').textContent = V; $('sub').textContent = '1辺が1cmの立方体（1cm³）が ' + V + ' 個分';
  $('sF').textContent = b + ' × ' + a + ' × ' + c + ' ＝ ' + V; $('sL').textContent = b + ' × ' + a + ' ＝ ' + a * b + ' 個'; $('sS').textContent = S + ' cm²';
  $('resNote').innerHTML = '<strong>1だんに ' + a * b + ' 個、それが ' + c + ' だん。</strong><br>直方体の体積は、1cm³の立方体が何個分あるかで表します。1だん目に「たて×横」＝' + a * b + '個ならび、それが高さの分だけ' + c + 'だん重なるので、' + a * b + '×' + c + '＝' + V + '個。だから <b>直方体の体積＝たて×横×高さ</b> です。' + (a === b && b === c ? '<br>3つの辺が同じ長さなので、これは立方体です（立方体の体積＝1辺×1辺×1辺）。' : '') + (V >= 1000 ? '<br>1000cm³＝1L（リットル）なので、この箱には ' + (V / 1000) + ' L の水が入ります。' : '');
  window.SHARE = 'たて' + b + 'cm・横' + a + 'cm・高さ' + c + 'cmの直方体は、1cm³の積み木' + V + '個分📦\n体積の公式を積み木で確かめる3D👇';
}
['a', 'b', 'c'].forEach(k => $(k).addEventListener('input', draw));
$('lay').addEventListener('input', () => { $('lay').dataset.full = '0'; draw(); });
let playing = false, acc = 0;
$('playBtn').onclick = () => { playing = true; $('lay').value = 0; $('lay').dataset.full = '0'; draw(); };
v.onFrame((t, dt) => { if (!playing) return; acc += dt; if (acc > 0.7) { acc = 0; const c = +$('c').value, l = +$('lay').value; if (l >= c) { playing = false; return; } $('lay').value = l + 1; draw(); } });
$('lay').dataset.full = '1'; draw();
