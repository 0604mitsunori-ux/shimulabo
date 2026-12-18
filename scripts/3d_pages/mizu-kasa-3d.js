import { THREE, createView, mat, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1.6, 0], dist: 20, th: 0.35, ph: 0.3 }, front: { tgt: [0, 1.6, 0], dist: 20, th: 0, ph: 0.03 }, top: { tgt: [0, 0, 0], dist: 20, th: 0, ph: 1.45 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 50,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat(0xe9e4d8)); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
const S = 3, N = 3, GAP = 0.9;   // 1Lます（10cmの立方体）を3つ
const waters = [], labs = [];
for (let i = 0; i < N; i++) {
  const x = (i - (N - 1) / 2) * (S + GAP), g = new THREE.BoxGeometry(S, S, S);
  const glass = new THREE.Mesh(g, mat(0xdfeef6, { transparent: true, opacity: 0.18, depthWrite: false })); glass.position.set(x, S / 2, 0); scene.add(glass);
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: 0x55606a })); e.position.copy(glass.position); scene.add(e);
  const pts = []; for (let k = 1; k < 10; k++) { const y = k / 10 * S, w = k === 5 ? 0.9 : 0.45; pts.push(x - S / 2, y, S / 2 + 0.01, x - S / 2 + w, y, S / 2 + 0.01); }
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); scene.add(new THREE.LineSegments(tg, new THREE.LineBasicMaterial({ color: 0x22262b })));
  const w = new THREE.Mesh(new THREE.BoxGeometry(S * 0.985, 1, S * 0.985), water(0.7)); w.position.set(x, 0, 0); scene.add(w); waters.push(w);
  labs.push(v.label('', [x, S + 0.5, 0]));
}
let ml = 1300, shown = 1300;
function draw() {
  const L = Math.floor(ml / 1000), dL = Math.floor(ml % 1000 / 100), m = ml % 100;
  const parts = []; if (L) parts.push(L + ' L'); if (dL) parts.push(dL + ' dL'); if (m) parts.push(m + ' mL');
  $('big').textContent = parts.join(' ') || '0'; $('sub').textContent = '1Lます ' + N + ' つに入っている水のかさ';
  $('sL').textContent = (ml / 1000) + ' L'; $('sD').textContent = (ml / 100) + ' dL'; $('sM').textContent = ml.toLocaleString() + ' mL';
  $('resNote').innerHTML = '<strong>1 L ＝ 10 dL ＝ 1000 mL。</strong><br>1Lますの1目もりは <b>1 dL</b>（デシリットル）です。1 dL ＝ 100 mL なので、' + (ml ? 'いまの水のかさは ' + (parts.join(' ') || '0') + ' ＝ <b>' + (ml / 100) + ' dL</b> ＝ <b>' + ml.toLocaleString() + ' mL</b> と、3通りに表せます。' : '水を入れてみましょう。') + '<br>（例）牛にゅうパックは 1 L（＝1000 mL）、給食の牛にゅうは 200 mL（＝2 dL）、ペットボトルは 500 mL（＝5 dL）です。<br>1Lますは、内側が たて10cm×横10cm×高さ10cm の箱です。だから 1 L ＝ 1000 cm³、1 mL ＝ 1 cm³ になります（体積は5年生で学びます）。';
  window.SHARE = (parts.join(' ') || '0') + ' は ' + (ml / 100) + ' dL ＝ ' + ml.toLocaleString() + ' mL🥛\n1Lますで、かさの単位を確かめる3D👇';
}
const add = d => { ml = Math.max(0, Math.min(N * 1000, ml + d)); draw(); };
$('addL').onclick = () => add(1000); $('addD').onclick = () => add(100); $('addM').onclick = () => add(10); $('subD').onclick = () => add(-100); $('reset').onclick = () => { ml = 0; draw(); };
$('pres').innerHTML = [['牛にゅうパック 1L', 1000], ['ペットボトル 500mL', 500], ['給食の牛にゅう 200mL', 200], ['大きいペットボトル 2L', 2000]].map(p => '<button data-ml="' + p[1] + '">' + p[0] + '</button>').join('');
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; ml = +b.dataset.ml; draw(); });
v.onFrame((t, dt) => {
  shown += (ml - shown) * Math.min(1, dt * 6);
  for (let i = 0; i < N; i++) { const a = Math.max(0, Math.min(1000, shown - i * 1000)), h = a / 1000 * S; waters[i].visible = h > 0.004; waters[i].scale.y = Math.max(0.004, h); waters[i].position.y = h / 2; const q = Math.max(0, Math.min(1000, ml - i * 1000)); labs[i].set(q ? (q === 1000 ? '1 L' : (q / 100) + ' dL') : 'から'); }
});
draw();
