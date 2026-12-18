import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, H = 5, BETA = 60, K = 1 / Math.tan(BETA * PI / 180);   // 母線は水平から60°。半径 = K × 高さ
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 26, th: 0.5, ph: 0.3 }, top: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 1.45 }, side: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 0.02 }, face: { tgt: [0, 0, 0], dist: 26, th: 0, ph: 0.3 } },
  camRow: '#camRow', bg: 0xf3f0ea, minDist: 8, maxDist: 70, shadows: false,
});
const { scene } = v;
const coneM = mat(0x8fb8d8, { transparent: true, opacity: 0.4, side: THREE.DoubleSide, depthWrite: false });
const up = new THREE.Mesh(new THREE.ConeGeometry(K * H, H, 64, 1, true), coneM); up.rotation.x = PI; up.position.y = H / 2; scene.add(up);
const dn = new THREE.Mesh(new THREE.ConeGeometry(K * H, H, 64, 1, true), coneM); dn.position.y = -H / 2; scene.add(dn);
const plane = new THREE.Mesh(new THREE.PlaneGeometry(12, 9), new THREE.MeshBasicMaterial({ color: 0xe9a23b, transparent: true, opacity: 0.28, side: THREE.DoubleSide, depthWrite: false })); scene.add(plane);
const curve = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xd6352b })); scene.add(curve);
const tube = new THREE.Group(); scene.add(tube);
const PRE = [['円', 0, 2], ['だ円', 35, 1.2], ['放物線', 60, 1], ['双曲線', 90, 1]];
$('pres').innerHTML = PRE.map((p, i) => '<button data-i="' + i + '">' + p[0] + '</button>').join('');
function draw() {
  const phi = +$('phi').value, d = +$('d').value, f = phi * PI / 180, c = Math.cos(f), s = Math.sin(f);
  const n = new THREE.Vector3(-s, c, 0); plane.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n); plane.position.copy(n).multiplyScalar(d);
  tube.clear(); const N = 720, pts = []; let prev = null;
  for (let i = 0; i <= N; i++) {
    const th = i / N * 2 * PI, den = c - K * s * Math.cos(th); let p = null;
    if (Math.abs(den) > 1e-6) { const y = d / den; if (Math.abs(y) <= H) p = new THREE.Vector3(K * y * Math.cos(th), y, K * y * Math.sin(th)); }
    if (p && prev && Math.sign(p.y) === Math.sign(prev.y) && p.distanceTo(prev) < 1.2) pts.push(prev, p);
    prev = p;
  }
  for (let i = 0; i < pts.length; i += 2) { const a = pts[i], b = pts[i + 1], l = a.distanceTo(b); if (l < 1e-4) continue; const m = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, l, 6), mat(0xd6352b)); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize()); tube.add(m); }
  curve.geometry.dispose(); curve.geometry = new THREE.BufferGeometry().setFromPoints(pts);
  let kind, why;
  if (Math.abs(d) < 1e-9) { kind = phi < BETA ? '1つの点' : phi === BETA ? '1本の直線' : '交わる2本の直線'; why = '平面が円すいの頂点を通るときは、切り口は曲線になりません（点・1本の直線・交わる2本の直線）。平面の位置を動かしてみましょう。'; }
  else if (phi === 0) { kind = '円'; why = '平面が軸に垂直なとき、切り口は<b>円</b>です。'; }
  else if (phi < BETA) { kind = 'だ円'; why = '平面のかたむき（' + phi + '°）が母線のかたむき（' + BETA + '°）より<b>小さい</b>とき、平面は片方の円すいをななめに横切り、切り口は閉じた<b>だ円</b>になります。'; }
  else if (phi === BETA) { kind = '放物線'; why = '平面のかたむきが母線のかたむき（' + BETA + '°）と<b>ちょうど同じ</b>（母線に平行）とき、切り口は閉じずに、片方へどこまでも開いた<b>放物線</b>になります。'; }
  else { kind = '双曲線'; why = '平面のかたむき（' + phi + '°）が母線のかたむき（' + BETA + '°）より<b>大きい</b>とき、平面は上と下の両方の円すいを切り、2つに分かれた<b>双曲線</b>になります。'; }
  $('phiL').textContent = phi + '°'; $('dL').textContent = (d >= 0 ? '+' : '') + d.toFixed(1);
  $('big').textContent = kind; $('sub').textContent = '円すいを平面で切ったときの、切り口の形';
  $('sA').textContent = phi + '°'; $('sB').textContent = BETA + '°'; $('sE').textContent = Math.abs(d) < 1e-9 ? '—' : phi === 0 ? '0（円）' : (Math.sin(f) / Math.sin(BETA * PI / 180)).toFixed(2) + (phi < BETA ? '（1より小さい）' : phi === BETA ? '（ちょうど1）' : '（1より大きい）');
  $('resNote').innerHTML = '<strong>切り方を変えるだけで、円・だ円・放物線・双曲線が全部出てくる。</strong><br>' + why + '<br>この4つの曲線をまとめて<b>円すい曲線（二次曲線）</b>といいます。x と y の2次式で表せる曲線で、離心率 e が 0 なら円、0＜e＜1 ならだ円、e＝1 なら放物線、e＞1 なら双曲線です。<br><span style="font-size:12.5px">※ 模型は、母線が水平から60°かたむいた円すいを、上下に2つつないだものです。</span>';
  window.SHARE = '円すいを切ると、切り口は' + kind + '。かたむきを変えると円→だ円→放物線→双曲線に🔺\n円すい曲線を3Dで👇';
  $('pres').querySelectorAll('button').forEach((b, i) => b.classList.toggle('on', PRE[i][1] === phi && (PRE[i][0] === kind)));
}
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const p = PRE[+b.dataset.i]; $('phi').value = p[1]; $('d').value = p[2]; draw(); });
$('phi').addEventListener('input', draw); $('d').addEventListener('input', draw);
draw();
