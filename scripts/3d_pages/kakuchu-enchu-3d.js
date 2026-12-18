import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 2.5, 0], dist: 20, th: 0.6, ph: 0.4 }, top: { tgt: [0, 2.5, 0], dist: 20, th: 0, ph: 1.45 }, side: { tgt: [0, 2.5, 0], dist: 20, th: 0, ph: 0.02 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 6, maxDist: 60,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), mat(0xe9e4d8)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
const BASES = [[3, '三角'], [4, '四角'], [5, '五角'], [6, '六角'], [8, '八角'], [0, '円']];
let n = 3, kind = 'chu', grp = null; const dots = [];
$('bases').innerHTML = BASES.map(([k, t], i) => '<button data-n="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + t + '</button>').join('');
$('kinds').innerHTML = '<button data-k="chu" class="on">柱（角柱・円柱）</button><button data-k="sui">すい（角すい・円すい）</button>';
const side = mat(0x8fb8d8, { transparent: true, opacity: 0.78, side: THREE.DoubleSide }), base = mat(0xe9a23b, { side: THREE.DoubleSide }), lineM = new THREE.LineBasicMaterial({ color: 0x22262b }), dotM = mat(0xd6352b);
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp);
  const R = 2.6, H = 5, seg = n || 64, chu = kind === 'chu';
  const g = new THREE.CylinderGeometry(chu ? R : 0, R, H, seg, 1, true); const m = new THREE.Mesh(g, side); m.position.y = H / 2; m.castShadow = true; grp.add(m);
  const cap = y => { const c = new THREE.Mesh(new THREE.CircleGeometry(R, seg), base); c.rotation.x = -PI / 2; c.rotation.z = n ? PI / 2 - PI / seg + (seg % 2 ? PI / seg : 0) : 0; c.position.y = y; return c; };
  // CylinderGeometry の頂点は θ=0 が +z。CircleGeometry（xy平面で θ=0 が +x）を x軸で倒すと合わないので、底面は自前で作る
  const poly = y => { const s = new THREE.Shape(); for (let i = 0; i < seg; i++) { const a = i / seg * 2 * PI; i ? s.lineTo(R * Math.sin(a), -R * Math.cos(a)) : s.moveTo(R * Math.sin(a), -R * Math.cos(a)); } s.closePath(); const c = new THREE.Mesh(new THREE.ShapeGeometry(s), base); c.rotation.x = -PI / 2; c.position.y = y; return c; };
  void cap; grp.add(poly(0.01)); if (chu) grp.add(poly(H));
  if (n) { const e = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.CylinderGeometry(chu ? R : 0, R, H, seg, 1, false)), lineM); e.position.y = H / 2; grp.add(e);
    if ($('dots').checked) { for (let i = 0; i < n; i++) { const a = i / n * 2 * PI; for (const y of chu ? [0, H] : [0]) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 12), dotM); d.position.set(R * Math.sin(a), y, R * Math.cos(a)); grp.add(d); } } if (!chu) { const d = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 12), dotM); d.position.set(0, H, 0); grp.add(d); } }
  }
  const nm = n ? BASES.find(b => b[0] === n)[1] : '円', name = n ? nm + (chu ? '柱' : 'すい') : (chu ? '円柱' : '円すい');
  const F = n ? (chu ? n + 2 : n + 1) : (chu ? 3 : 2), E = n ? (chu ? 3 * n : 2 * n) : 0, V = n ? (chu ? 2 * n : n + 1) : (chu ? 0 : 1);
  $('big').textContent = name; $('sub').textContent = '底面は' + (n ? '正' + nm + '形' : '円') + '、側面は' + (n ? (chu ? '長方形が ' + n + ' つ' : '二等辺三角形が ' + n + ' つ') : '曲面（ひらくと' + (chu ? '長方形' : 'おうぎ形') + '）');
  $('sF').textContent = n ? F + ' つ（底面 ' + (chu ? 2 : 1) + '＋側面 ' + n + '）' : (chu ? '底面 2・側面 1（曲面）' : '底面 1・側面 1（曲面）'); $('sE').textContent = n ? E + ' 本' : '—（辺はありません）'; $('sV').textContent = n ? V + ' こ' : (chu ? '—' : '1 こ（頂点）');
  $('resNote').innerHTML = n ? '<strong>' + name + '：面 ' + F + '・辺 ' + E + '・頂点 ' + V + '。</strong><br>' + (chu ? '底面が' + n + '角形の角柱では、<b>面＝' + n + '＋2</b>、<b>辺＝' + n + '×3</b>、<b>頂点＝' + n + '×2</b> になります。2つの底面は合同で平行、側面は底面に垂直な長方形です。' : '底面が' + n + '角形の角すいでは、<b>面＝' + n + '＋1</b>、<b>辺＝' + n + '×2</b>、<b>頂点＝' + n + '＋1</b> になります。') + '<br>どの立体でも、頂点 − 辺 ＋ 面 ＝ ' + V + ' − ' + E + ' ＋ ' + F + ' ＝ <b>' + (V - E + F) + '</b> です（オイラーの多面体定理）。'
    : '<strong>' + name + 'の側面は、平らではなく曲面。</strong><br>' + (chu ? '円柱は、2つの底面が合同な円で平行、側面は曲面です。側面を切りひらくと長方形になり、その横の長さは底面の円周と同じです。' : '円すいは、底面が円で、側面は曲面です。側面を切りひらくと、おうぎ形になります。') + '底面の角を増やしていくと（三角→四角→…→八角）、形がだんだん' + name + 'に近づきます。';
  window.SHARE = name + 'の面・辺・頂点の数は？' + (n ? '面' + F + '・辺' + E + '・頂点' + V : '') + '\n角柱と円柱を3Dで回して確かめる👇';
}
$('bases').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; n = +b.dataset.n; $('bases').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
$('kinds').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; kind = b.dataset.k; $('kinds').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); build(); });
$('dots').addEventListener('change', build);
build();
