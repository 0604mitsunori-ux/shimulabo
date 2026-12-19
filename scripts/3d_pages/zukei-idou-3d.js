import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, line, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, -1], dist: 25, th: 0.3, ph: 0.85 }, top: { tgt: [0, 0, -1], dist: 25, th: 0, ph: 1.45 }, low: { tgt: [0, 0.6, -1], dist: 22, th: 0.7, ph: 0.3 } },
  camRow: '#camRow', bg: 0xf3f1ec, minDist: 8, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(18, 18), mat(0xffffff)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const grid = new THREE.GridHelper(18, 18, 0x8a8f98, 0xd5d9de); scene.add(grid);
scene.add(line([[-9, 0.01, 0], [9, 0.01, 0]], 0x22262b), line([[0, 0.01, -9], [0, 0.01, 9]], 0x22262b));
v.label('O', [0.25, 0.1, 0.35], { sub: true }); v.label('x', [8.6, 0.1, 0.4], { sub: true }); v.label('y', [0.4, 0.1, -8.6], { sub: true });
const SRC = [[1, 1], [5, 1], [2, 4]], NAME = ['A', 'B', 'C'];
const W = (p, h = 0) => new THREE.Vector3(p[0], h + 0.04, -p[1]);
function triMesh(color, opacity) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3));
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color, side: THREE.DoubleSide, transparent: opacity < 1, opacity, roughness: 0.7 })); m.frustumCulled = false;
  m.setPts = ps => { ps.forEach((p, i) => g.attributes.position.setXYZ(i, p.x, p.y, p.z)); g.attributes.position.needsUpdate = true; g.computeVertexNormals(); };
  return m;
}
const ghost = triMesh(0x9aa3ad, 0.45), tri = triMesh(0xe2574c, 0.95), goalL = line([[0, 0, 0], [0, 0, 0]], 0xe2574c, { dashed: true, loop: true });
scene.add(ghost, tri, goalL); ghost.setPts(SRC.map(p => W(p)));
const dots = SRC.map(() => { const s = new THREE.Mesh(new THREE.SphereGeometry(0.14, 16, 12), mat(0xb3261e)); scene.add(s); return s; });
const lblS = SRC.map((p, i) => v.label(NAME[i], W(p, 0.2).toArray(), { sub: true })), lblM = SRC.map((p, i) => v.label(NAME[i] + '′', [0, 0, 0], { accent: true }));
const paths = SRC.map(() => { const l = line([[0, 0, 0], [0, 0, 0]], 0x2c6b86); scene.add(l); return l; });
const axisL = line([[0, 0.02, -9], [0, 0.02, 9]], 0x3f9d5a); scene.add(axisL);
const pivot = new THREE.Mesh(new THREE.SphereGeometry(0.18, 16, 12), mat(0x3f9d5a)); pivot.position.y = 0.1; scene.add(pivot);
$('kind').innerHTML = '<button data-k="para" class="on">平行移動</button><button data-k="rot">回転移動</button><button data-k="sym">対称移動</button>';
let kind = 'para', k = 1;
const val = id => +$(id).value;
function at(p, kk) {   // kk：0（もと）〜1（移動後）
  if (kind === 'para') return W([p[0] + val('dx') * kk, p[1] + val('dy') * kk]);
  if (kind === 'rot') { const a = val('ang') * PI / 180 * kk; return W([p[0] * Math.cos(a) - p[1] * Math.sin(a), p[0] * Math.sin(a) + p[1] * Math.cos(a)]); }
  const ax = val('ax'), th = PI * kk; return W([ax + (p[0] - ax) * Math.cos(th), p[1]], Math.abs(p[0] - ax) * Math.sin(th));
}
const r2 = x => Math.round(x * 100) / 100;
function draw() {
  const now = SRC.map(p => at(p, k)), end = SRC.map(p => at(p, 1));
  tri.setPts(now); goalL.set(end);
  now.forEach((p, i) => { dots[i].position.copy(p); lblM[i].at(p.x, p.y + 0.25, p.z); const n = 24, pts = []; for (let j = 0; j <= n; j++) pts.push(at(SRC[i], k * j / n)); paths[i].set(pts); });
  axisL.visible = kind === 'sym'; axisL.position.x = val('ax'); pivot.visible = kind === 'rot';
  $('fPara').style.display = kind === 'para' ? '' : 'none'; $('fRot').style.display = kind === 'rot' ? '' : 'none'; $('fSym').style.display = kind === 'sym' ? '' : 'none';
  $('dxL').textContent = (val('dx') > 0 ? '右へ ' : val('dx') < 0 ? '左へ ' : '') + Math.abs(val('dx')); $('dyL').textContent = (val('dy') > 0 ? '上へ ' : val('dy') < 0 ? '下へ ' : '') + Math.abs(val('dy'));
  $('angL').textContent = (val('ang') >= 0 ? '反時計回りに ' : '時計回りに ') + Math.abs(val('ang')) + '°'; $('axL').textContent = '直線 x ＝ ' + val('ax');
  const a1 = at(SRC[0], 1), ax = r2(a1.x), ay = r2(-a1.z);
  let name, sub, s1, s2, note;
  if (kind === 'para') {
    const d = Math.hypot(val('dx'), val('dy')); name = '平行移動'; sub = '図形を、一定の方向に、一定のきょりだけずらす';
    s1 = 'AA′・BB′・CC′ は平行で、長さが等しい'; s2 = '移動のきょり ' + r2(d);
    note = '<strong>対応する点をむすんだ線分（AA′、BB′、CC′）は、どれも平行で、長さが等しくなります。</strong><br>いまは、右へ ' + val('dx') + '、上へ ' + val('dy') + ' だけ動かしています。きょりは √(' + val('dx') + '²＋' + val('dy') + '²) ＝ 約 ' + r2(d) + ' です。図形の向きは変わりません。';
  } else if (kind === 'rot') {
    name = '回転移動'; sub = '図形を、1つの点（回転の中心 O）のまわりに、一定の角度だけ回す';
    s1 = 'OA＝OA′、∠AOA′＝∠BOB′＝∠COC′'; s2 = '回転の角 ' + Math.abs(val('ang')) + '°';
    note = '<strong>対応する点は、回転の中心 O から等しいきょりにあります（OA＝OA′）。対応する点と中心をむすんでできる角は、どれも等しくなります。</strong><br>青い線は、頂点が通った道すじ（円の一部）です。' + (Math.abs(val('ang')) === 180 ? '180°の回転移動を、<b>点対称移動</b>といいます。' : 'スライダーを 180° にすると、点対称移動になります。');
  } else {
    name = '対称移動'; sub = '図形を、1本の直線（対称の軸）を折り目にして、折り返す';
    s1 = '対称の軸は、AA′・BB′・CC′ の垂直二等分線'; s2 = '対称の軸 x ＝ ' + val('ax');
    note = '<strong>対応する点をむすんだ線分（AA′ など）は、対称の軸と垂直に交わり、その交点で2等分されます。</strong><br>緑の線が対称の軸です。「動かす」をおすと、紙を折り返すように、図形が空中を通ってうら返ります。移動後の図形は、もとの図形と向き（頂点のならぶ順）が反対になります。';
  }
  $('big').textContent = name; $('sub').textContent = sub; $('sA').textContent = s1; $('sB').textContent = s2; $('sC').textContent = '（' + ax + '，' + ay + '）';
  $('resNote').innerHTML = note + '<br>どの移動でも、<b>図形の形と大きさは変わりません</b>（もとの図形と合同）。<br><span style="font-size:12.5px">※ 灰色がもとの三角形 ABC、赤が移動した三角形 A′B′C′、赤い点線が移動後の位置です。もとの頂点は A(1，1)、B(5，1)、C(2，4)。</span>';
  window.SHARE = '図形の移動（' + name + '）を3Dで動かして確かめる📐\n平行移動・回転移動・対称移動のちがいが、動きで分かる👇';
}
function play() { A.stop(); k = 0; draw(); A.run(kind === 'sym' ? 2.2 : 1.8, kk => { k = kk; draw(); }, { e: ease.io, delay: 0.25, done: () => { const c = at(SRC[2], 1); burst(v, [c.x, 0.6, c.z], { n: 36, speed: 3.5 }); } }); }
$('kind').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; kind = b.dataset.k; $('kind').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); play(); });
['dx', 'dy', 'ang', 'ax'].forEach(id => $(id).addEventListener('input', () => { A.stop(); k = 1; draw(); }));
$('playBtn').addEventListener('click', play);
k = 1; draw(); play();
