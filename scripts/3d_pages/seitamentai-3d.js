import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 14, th: 0.5, ph: 0.35 }, top: { tgt: [0, 0, 0], dist: 14, th: 0, ph: 1.45 }, front: { tgt: [0, 0, 0], dist: 14, th: 0, ph: 0 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 5, maxDist: 40, shadows: false,
});
const { scene } = v;
// [名前, 面の形, 1つの頂点に集まる面の数, 頂点, 辺, 面, 色, 作り方]
const P = {
  t4: ['正四面体', '正三角形', 3, 4, 6, 4, 0xe9a23b, () => new THREE.TetrahedronGeometry(3.2)],
  t6: ['正六面体（立方体）', '正方形', 3, 8, 12, 6, 0x4f9fd8, () => new THREE.BoxGeometry(3.6, 3.6, 3.6)],
  t8: ['正八面体', '正三角形', 4, 6, 12, 8, 0x6fb36a, () => new THREE.OctahedronGeometry(3.2)],
  t12: ['正十二面体', '正五角形', 3, 20, 30, 12, 0x9a7fd1, () => new THREE.DodecahedronGeometry(3.1)],
  t20: ['正二十面体', '正三角形', 5, 12, 30, 20, 0xd9644a, () => new THREE.IcosahedronGeometry(3.1)],
};
$('polys').innerHTML = Object.entries(P).map(([k, p], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + p[0].replace(/（.*/, '') + '</button>').join('');
let cur = 't4', grp = null;
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  const [name, face, k, V, E, F, col, make] = P[cur], g = make();
  grp.add(new THREE.Mesh(g, mat(col, { flatShading: true, transparent: true, opacity: $('see').checked ? 0.45 : 1, side: THREE.DoubleSide, depthWrite: !$('see').checked })));
  const eg = new THREE.EdgesGeometry(g, 1); grp.add(new THREE.LineSegments(eg, new THREE.LineBasicMaterial({ color: 0x22262b })));
  // 頂点の玉（重なりをのぞく）
  const seen = new Set(), pos = g.attributes.position, dm = mat(0x22262b);
  for (let i = 0; i < pos.count; i++) { const key = [pos.getX(i), pos.getY(i), pos.getZ(i)].map(x => x.toFixed(3)).join(','); if (seen.has(key)) continue; seen.add(key); const d = new THREE.Mesh(new THREE.SphereGeometry(0.1, 12, 8), dm); d.position.set(pos.getX(i), pos.getY(i), pos.getZ(i)); grp.add(d); }
  $('big').textContent = name; $('sub').textContent = 'どの面も合同な' + face + '。どの頂点にも面が ' + k + ' つずつ集まる';
  $('sV').textContent = V + ' こ'; $('sE').textContent = E + ' 本'; $('sF').textContent = F + ' つ';
  const ang = { 正三角形: 60, 正方形: 90, 正五角形: 108 }[face];
  $('resNote').innerHTML = '<strong>頂点 ' + V + ' − 辺 ' + E + ' ＋ 面 ' + F + ' ＝ 2。</strong><br>正多面体は、①どの面もすべて合同な正多角形で、②どの頂点にも同じ数の面が集まっている、へこみのない立体です。' + name.replace(/（.*/, '') + 'では、1つの頂点に' + face + '（1つの角は' + ang + '°）が' + k + 'つ集まり、角の合計は ' + ang * k + '° です。<br>1つの頂点に集まる角の合計は、<b>360°より小さく</b>なければ立体になりません（360°だと平らになってしまいます）。この条件に合うのは、正三角形が3・4・5つ、正方形が3つ、正五角形が3つの <b>5通りだけ</b>。だから正多面体は5種類しかありません。<br>辺の数は、面の数×1つの面の辺の数÷2（' + F + '×' + (face === '正三角形' ? 3 : face === '正方形' ? 4 : 5) + '÷2＝' + E + '）で求められます。';
  window.SHARE = name.replace(/（.*/, '') + 'は、頂点' + V + '・辺' + E + '・面' + F + '。頂点−辺＋面＝2🔷\n5つの正多面体を3Dで回す👇';
}
$('polys').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; cur = b.dataset.k; $('polys').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
$('see').addEventListener('change', build);
v.onFrame((t, dt) => { if (grp && $('spin').checked) grp.rotation.y += dt * 0.5; });
build();
