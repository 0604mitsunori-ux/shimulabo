import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [2, 2, 0], dist: 24, th: 0.5, ph: 0.35 }, top: { tgt: [2, 0, 0], dist: 24, th: 0, ph: 1.45 }, front: { tgt: [2, 2, 0], dist: 24, th: 0, ph: 0.03 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 70,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(90, 90), mat(0xe9e4d8)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
// 元の立体（長さの単位 cm）：[名前, 作り方(倍率), 表面積, 体積, 高さ, 幅]
const U = 2;
const SH = {
  cube: ['立方体（1辺2cm）', k => new THREE.BoxGeometry(U * k, U * k, U * k), 6 * U * U, U ** 3, U, U],
  cyl: ['円柱（半径1cm・高さ2cm）', k => new THREE.CylinderGeometry(k, k, U * k, 48), 2 * PI + 2 * PI * U, PI * U, U, 2],
  cone: ['円すい（半径1cm・高さ2cm）', k => new THREE.ConeGeometry(k, U * k, 48), PI + PI * Math.sqrt(5), PI * U / 3, U, 2],
  ball: ['球（半径1cm）', k => new THREE.SphereGeometry(k, 48, 32), 4 * PI, 4 / 3 * PI, 2, 2],
};
$('shapes').innerHTML = Object.entries(SH).map(([k, s], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + s[0].replace(/（.*/, '') + '</button>').join('');
let cur = 'cube', grp = null; const lA = v.label('', [0, 0, 0]), lB = v.label('', [0, 0, 0], { accent: true });
const fr = x => Number.isInteger(x) ? String(x) : (Math.round(x * 1000) / 1000).toString();
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  const k = +$('k').value, [name, make, S, V, h, w] = SH[cur];
  const put = (kk, x, col) => { const g = make(kk); const m = new THREE.Mesh(g, mat(col)); m.position.set(x, h * kk / 2, 0); m.castShadow = m.receiveShadow = true; grp.add(m); if (cur === 'cube') { const e = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: 0x22262b })); e.position.copy(m.position); grp.add(e); } };
  const xb = w / 2 + 1.5 + w * k / 2; put(1, 0, 0xe9a23b); put(k, xb, 0x4f9fd8);
  // 立方体で倍率が整数のときは、小さい立方体に分けた線をかく
  if (cur === 'cube' && Number.isInteger(k) && k > 1) { const pts = [], L = U * k, x0 = xb - L / 2; for (let i = 1; i < k; i++) { const t = i * U; for (const y of [0, L]) pts.push(x0 + t, y, -L / 2, x0 + t, y, L / 2, x0, y, -L / 2 + t, x0 + L, y, -L / 2 + t); for (const z of [-L / 2, L / 2]) pts.push(x0 + t, 0, z, x0 + t, L, z, x0, t, z, x0 + L, t, z); for (const x of [x0, x0 + L]) pts.push(x, t, -L / 2, x, t, L / 2, x, 0, -L / 2 + t, x, L, -L / 2 + t); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); grp.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x22262b, transparent: true, opacity: 0.45 }))); }
  lA.set('もとの立体'); lA.at(0, h + 0.5, 0); lB.set(fr(k) + '倍に拡大'); lB.at(xb, h * k + 0.5, 0);
  v.goal.tgt.set(xb / 2, h * k / 2, 0); v.goal.dist = 14 + k * 4.5;
  $('kL').textContent = fr(k) + ' 倍';
  $('big').textContent = fr(k ** 3); $('sub').textContent = '相似比が 1 : ' + fr(k) + ' のとき、体積の比は 1 : ' + fr(k) + '³ ＝ 1 : ' + fr(k ** 3);
  $('sL').textContent = '1 : ' + fr(k); $('sA').textContent = '1 : ' + fr(k * k) + '（' + S.toFixed(1) + ' → ' + (S * k * k).toFixed(1) + ' cm²）'; $('sV').textContent = '1 : ' + fr(k ** 3) + '（' + V.toFixed(1) + ' → ' + (V * k ** 3).toFixed(1) + ' cm³）';
  $('resNote').innerHTML = '<strong>長さが' + fr(k) + '倍なら、表面積は' + fr(k * k) + '倍、体積は' + fr(k ** 3) + '倍。</strong><br>相似な立体で、相似比が m : n のとき、<b>表面積の比は m² : n²</b>、<b>体積の比は m³ : n³</b> になります。面積は「たて×横」で長さを2回、体積は「たて×横×高さ」で長さを3回かけるからです。' + (cur === 'cube' && Number.isInteger(k) && k > 1 ? '<br>右の立方体には、もとの立方体が ' + k + '×' + k + '×' + k + '＝<b>' + k ** 3 + '個</b> 入ります（線で区切ってあります）。' : '') + '<br>（例）同じ形のペットボトルで高さが2倍なら、入る量は8倍。Lサイズのピザ（直径1.5倍）の面積は2.25倍です。';
  window.SHARE = '長さを' + fr(k) + '倍にすると、表面積は' + fr(k * k) + '倍、体積は' + fr(k ** 3) + '倍📦\n相似な立体の体積比を3Dで👇';
}
$('shapes').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('shapes').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
$('k').addEventListener('input', build);
build();
