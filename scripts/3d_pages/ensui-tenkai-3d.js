import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, lerp, line, burst } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [3, 1.5, 0], dist: 32, th: 0.5, ph: 0.6 }, top: { tgt: [4, 0, 0], dist: 34, th: 0, ph: 1.45 }, side: { tgt: [2, 2.5, 0], dist: 30, th: 0, ph: 0.12 } },
  camRow: '#camRow', bg: 0xf1f0ec, minDist: 8, maxDist: 80,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), mat(0xe9e5dc)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 側面（円すいの面〜おうぎ形まで形を変える）
const NU = 96, geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(new Float32Array((NU + 1) * 2 * 3), 3));
{ const idx = []; for (let i = 0; i < NU; i++) { const a = i * 2, b = a + 1, c = a + 2, d = a + 3; idx.push(a, c, b, b, c, d); } geo.setIndex(idx); }
const side = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf0a23c, side: THREE.DoubleSide, roughness: 0.75 })); side.castShadow = true; side.frustumCulled = false; scene.add(side);
const rim = line([[0, 0, 0], [0, 0, 0]], 0xd6352b), seamA = line([[0, 0, 0], [0, 0, 0]], 0x22262b), seamB = line([[0, 0, 0], [0, 0, 0]], 0x22262b); scene.add(rim, seamA, seamB);
// 底面（円）。側面と1点でつながったまま、ぱたんと開く
const hinge = new THREE.Group(); scene.add(hinge);
const disk = new THREE.Mesh(new THREE.CircleGeometry(1, 72), new THREE.MeshStandardMaterial({ color: 0x5b9bd5, side: THREE.DoubleSide, roughness: 0.75 })); disk.rotation.x = -PI / 2; hinge.add(disk);
const diskRim = line(Array.from({ length: 73 }, (_, i) => [Math.cos(i / 72 * 2 * PI), 0.01, Math.sin(i / 72 * 2 * PI)]), 0xd6352b); disk.add(diskRim); diskRim.rotation.x = PI / 2;
const lblL = v.label('母線', [0, 0, 0], { sub: true }), lblR = v.label('半径', [0, 0, 0], { sub: true }), lblA = v.label('', [0, 0, 0], { accent: true }), lblArc = v.label('', [0, 0, 0], { sub: true });
let k = 0;
const val = id => +$(id).value, r2 = x => Math.round(x * 100) / 100;
function draw() {
  const r = val('r'), l = Math.max(r + 0.5, val('l'));
  const R = lerp(r, l, k), th = 2 * PI * r / R, h = Math.sqrt(Math.max(0, l * l - R * R)), p = geo.attributes.position, rimP = [];
  for (let i = 0; i <= NU; i++) { const a = (i / NU - 0.5) * th; p.setXYZ(i * 2, 0, h + 0.02, 0); p.setXYZ(i * 2 + 1, R * Math.cos(a), 0.02, R * Math.sin(a)); rimP.push([R * Math.cos(a), 0.04, R * Math.sin(a)]); }
  p.needsUpdate = true; geo.computeVertexNormals(); rim.set(rimP);
  seamA.set([[0, h + 0.03, 0], rimP[0]]); seamB.set([[0, h + 0.03, 0], rimP[NU]]);
  hinge.position.set(R, 0.03, 0); hinge.rotation.z = -PI * k; disk.scale.set(r, r, 1); disk.position.set(-r, 0, 0);
  const deg = 360 * r / l;
  lblL.set('母線 ' + l + 'cm'); lblL.at(R * Math.cos(th / 2) / 2, h / 2 + 0.3, R * Math.sin(th / 2) / 2);
  lblR.set('半径 ' + r + 'cm'); lblR.at(hinge.position.x + r * (k * 2 - 1) * 0.55, 0.5 + r * Math.sin(PI * k) * 0.5, 0);
  lblA.show = k > 0.97; lblA.set('中心角 ' + r2(deg) + '°'); lblA.at(1.2, 0.4, 0);
  lblArc.show = k > 0.97; lblArc.set('弧の長さ ＝ 底面の円周 ＝ ' + (2 * r) + 'π cm'); lblArc.at(l * Math.cos(th / 2) * 0.9, 0.4, -l * Math.sin(th / 2) * 0.9);
  $('rL').textContent = r + ' cm'; $('lL').textContent = l + ' cm'; $('openL').textContent = Math.round(k * 100) + ' %';
  const S = l * r, T = S + r * r;
  $('big').textContent = r2(S) + 'π'; $('sub').textContent = '側面積 ＝ π × 母線 × 半径 ＝ π × ' + l + ' × ' + r + ' ≒ ' + r2(S * PI) + ' cm²';
  $('sA').textContent = r2(deg) + '°（360° × ' + r + '/' + l + '）'; $('sS').textContent = (2 * r) + 'π ≒ ' + r2(2 * r * PI) + ' cm'; $('sT').textContent = r2(T) + 'π ≒ ' + r2(T * PI) + ' cm²';
  $('resNote').innerHTML = '<strong>円すいの側面を切りひらくと、おうぎ形になります。おうぎ形の半径は母線の長さ、弧の長さは底面の円周と同じです。</strong><br>'
    + '半径 ' + l + 'cm の円の円周は ' + (2 * l) + 'π cm。おうぎ形の弧は ' + (2 * r) + 'π cm なので、おうぎ形は円の ' + r + '/' + l + ' にあたります。<br>'
    + '中心角 ＝ 360° × ' + r + '/' + l + ' ＝ <b>' + r2(deg) + '°</b>、側面積 ＝ π × ' + l + '² × ' + r + '/' + l + ' ＝ <b>' + r2(S) + 'π cm²</b><br>'
    + '底面積は π × ' + r + '² ＝ ' + (r * r) + 'π cm² なので、表面積は ' + r2(S) + 'π ＋ ' + (r * r) + 'π ＝ <b>' + r2(T) + 'π cm²</b> です。<br><span style="font-size:12.5px">※ 赤い線が、底面の円周と、それに重なるおうぎ形の弧です。母線は半径より長くなります。</span>';
  window.SHARE = '底面の半径' + r + 'cm・母線' + l + 'cmの円すいをひらくと、中心角' + r2(deg) + '°のおうぎ形に🍦\n円すいの展開図を3Dでひらいて確かめる👇';
}
function go(to) { A.stop(); const from = k; A.run(2.4 * Math.abs(to - from) + 0.2, kk => { k = lerp(from, to, kk); $('open').value = k * 100; draw(); }, { e: ease.io, done: () => { if (to === 1) burst(v, [val('l') * 0.5, 0.5, 0], { n: 40, speed: 4 }); $('playBtn').textContent = to === 1 ? '🍦 組み立てる' : '✂️ 切りひらく'; } }); }
$('playBtn').addEventListener('click', () => go(k > 0.5 ? 0 : 1));
$('open').addEventListener('input', () => { A.stop(); k = val('open') / 100; draw(); });
['r', 'l'].forEach(id => $(id).addEventListener('input', () => { if (val('l') <= val('r')) $('l').value = val('r') + 1; draw(); }));
draw(); A.wait(0.8, () => go(1));
