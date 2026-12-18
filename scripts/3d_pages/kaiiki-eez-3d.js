import { THREE, createView, mat, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, U = 0.1, NM = 1.852;   // 1海里 → 0.1、1海里 ＝ 1.852km
const v = createView($('view'), {
  views: { persp: { tgt: [10, 0.5, 0], dist: 36, th: 0.35, ph: 0.4 }, side: { tgt: [11, 1, 0], dist: 36, th: 0, ph: 0.08 }, near: { tgt: [1.5, 0.5, 0], dist: 12, th: 0.3, ph: 0.35 } },
  camRow: '#camRow', bg: 0xe4ecf2, minDist: 4, maxDist: 90, shadows: false,
});
const { scene } = v;
const DZ = 7, END = 250;
// 陸地（x<0）と海底
{ const s = new THREE.Shape(); s.moveTo(-4, -2.2); s.lineTo(-4, 0.9); s.lineTo(-0.6, 0.7); s.lineTo(0, 0); s.lineTo(3, -0.35); s.lineTo(14, -0.6); s.lineTo(18, -1.8); s.lineTo(END * U, -2.0); s.lineTo(END * U, -2.2); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: DZ, bevelEnabled: false }); g.translate(0, 0, -DZ / 2); scene.add(new THREE.Mesh(g, mat(0xb9a98c)));
  const top = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.06, DZ), mat(0x9dbb7f)); top.position.set(-2.3, 0.86, 0); top.rotation.z = -0.06; scene.add(top); }
const Z = [['領海', 0, 12, 0x1f5fa8], ['接続水域', 12, 24, 0x3f8fd8], ['排他的経済水域（EEZ）', 24, 200, 0x7fb6e2], ['公海', 200, END, 0xb9c6d2]];
for (const [name, a, b, col] of Z) { const m = new THREE.Mesh(new THREE.BoxGeometry((b - a) * U, 0.04, DZ), water(0.85, col)); m.position.set((a + b) / 2 * U, 0, 0); scene.add(m);
  v.label(name, [(a + Math.min(b, a + 60)) / 2 * U, 0.25, DZ / 2], { sub: true }); }
for (const d of [12, 24, 200]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.03, 2.6, DZ), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.35 })); l.position.set(d * U, 1.2, 0); scene.add(l); v.label(d + '海里（約' + Math.round(d * NM) + 'km）', [d * U, 2.7, 0]); }
v.label('領土', [-2.3, 1.3, 0], { sub: true }); v.label('基線（海岸線）', [0, 0.5, -DZ / 2], { sub: true });
// 領空：領土と領海の上
{ const m = new THREE.Mesh(new THREE.BoxGeometry(4 + 12 * U, 3.2, DZ), new THREE.MeshBasicMaterial({ color: 0xe9a23b, transparent: true, opacity: 0.12, depthWrite: false })); m.position.set((-4 + 12 * U) / 2, 2.5, 0); scene.add(m); v.label('領空（領土と領海の上）', [-1.2, 4.3, 0], { sub: true }); }
const ship = new THREE.Group(); { const h = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.16, 0.24), mat(0xd6352b)); h.position.y = 0.1; const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.2, 0.18), mat(0xffffff)); c.position.set(-0.12, 0.28, 0); ship.add(h, c); scene.add(ship); }
const lS = v.label('', [0, 0, 0], { accent: true });
const INFO = [
  ['領海', '沿岸国の主権がおよぶ（領土と同じあつかい）', '通ることはできる（無害通航権）。漁や調査は、その国の許可がなければできない', '海岸線（基線）から12海里までの海です。その国の法律がおよびます。外国の船には、沿岸国の平和や安全を害さないかぎり通りぬけてよい「無害通航権」があります。'],
  ['接続水域', '密輸・密入国などを取りしまれる', '航行は自由', '基線から24海里までのうち、領海の外側の海です。沿岸国は、通関・出入国管理・衛生などについて、法律違反を防ぐための取りしまりができます。'],
  ['排他的経済水域（EEZ）', '魚などの水産資源、石油・天然ガスなどの鉱産資源を利用する権利は沿岸国にある', '航行や上空の飛行、海底ケーブルをしくことは自由。漁や資源の調査は、沿岸国の許可が必要', '基線から200海里までのうち、領海の外側の海です。「排他的」は、ほかの国を入れないという意味で、資源についての権利を沿岸国だけがもちます。'],
  ['公海', 'どの国のものでもない', '航行も漁も自由（国際的な取り決めは守る）', '排他的経済水域の外側の海です。どの国の船も自由に使えます（公海自由の原則）。'],
];
function draw() {
  const d = +$('dist').value, i = d <= 12 ? 0 : d <= 24 ? 1 : d <= 200 ? 2 : 3, [name, right, other, about] = INFO[i];
  ship.position.set(d * U, 0.03, 0.8); lS.set('船：海岸から ' + d + ' 海里'); lS.at(d * U, 0.9, 0.8);
  $('distL').textContent = d + ' 海里（約 ' + Math.round(d * NM) + ' km）';
  $('big').textContent = name; $('sub').textContent = '海岸（基線）から ' + d + ' 海里 ＝ 約 ' + Math.round(d * NM) + ' km の海';
  $('sK').textContent = '約 ' + Math.round(d * NM) + ' km'; $('sR').textContent = right; $('sF').textContent = other;
  $('resNote').innerHTML = '<strong>' + name + '</strong><br>' + about + '<br><b>1海里は1,852m</b>。12海里は約22km、200海里は約370kmです。国の領域は、<b>領土・領海・領空</b>の3つからなります。領空は領土と領海の上の空で、排他的経済水域の上は領空ではありません。<br>日本は島国で、はなれた島も多いため、領海と排他的経済水域を合わせた面積は<b>約447万km²</b>（接続水域をふくむ）。国土の面積（約38万km²）の<b>約12倍</b>あります。<br><span style="font-size:12.5px">※ 高さと海の深さは、見やすいように大きくしてあります。となりの国とのきょりが近い海では、話し合いなどで境界を決めます。</span>';
  window.SHARE = '海岸から' + d + '海里（約' + Math.round(d * NM) + 'km）は「' + name + '」🚢\n領海12海里・EEZ200海里を3Dで見る👇';
}
$('dist').addEventListener('input', draw);
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; $('dist').value = b.dataset.d; draw(); });
draw();
