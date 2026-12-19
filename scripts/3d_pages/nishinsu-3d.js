import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, burst, sprite, tone } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { front: { tgt: [0, 2.2, 0], dist: 21, th: 0, ph: 0.22 }, persp: { tgt: [0, 2, 0], dist: 22, th: 0.5, ph: 0.4 }, top: { tgt: [0, 0, 0.5], dist: 22, th: 0, ph: 1.3 } },
  camRow: '#camRow', bg: 0x23272e, minDist: 6, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(70, 50), mat(0x2f343c)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const base = new THREE.Mesh(new THREE.BoxGeometry(17.4, 0.5, 3), mat(0x444b55)); base.position.y = 0.25; base.receiveShadow = true; scene.add(base);
const BX = i => (3.5 - i) * 2.05;   // i = けた（0 が右はし）
const bulbs = Array.from({ length: 8 }, (_, i) => {
  const g = new THREE.Group(); g.position.set(BX(i), 0.5, 0);
  const sock = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.4, 0.5, 20), mat(0x8a8f98)); sock.position.y = 0.25;
  const glass = new THREE.Mesh(new THREE.SphereGeometry(0.66, 24, 18), new THREE.MeshStandardMaterial({ color: 0x555b66, emissive: 0xffc83a, emissiveIntensity: 0, roughness: 0.3 })); glass.position.y = 1.05; glass.castShadow = true;
  const sw = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.16, 0.7), mat(0xd6352b)); sw.position.set(0, 0.1, 1.05);
  g.add(sock, glass, sw); scene.add(g);
  const w = sprite(String(2 ** i), { size: 0.62, color: '#cfd6de' }); w.position.set(BX(i), 0.4, 2.1); scene.add(w);
  const d = sprite('0', { size: 1.15, color: '#ffffff' }); d.position.set(BX(i), 3.0, 0); scene.add(d);
  const light = new THREE.PointLight(0xffc83a, 0, 6); light.position.set(BX(i), 1.6, 0.6); scene.add(light);
  return { g, glass, sw, d, light, on: 0, glow: 0, i, dv: -1 };
});
v.label('下の数字は、けたの重み（左へ1けたいくごとに2倍）', [0, 0.2, 3.6], { sub: true });
let n = 0, timer = 0, counting = false, touched = false;
function setDigit(b) { if (b.dv === b.on) return; b.dv = b.on; scene.remove(b.d); const d = sprite(String(b.on), { size: 1.15, color: b.on ? '#ffd45a' : '#7c8591' }); d.position.copy(b.d.position); scene.add(d); b.d = d; }
v.onFrame((t, dt) => { bulbs.forEach(b => { b.glow += (b.on - b.glow) * Math.min(1, dt * 12); b.glass.material.emissiveIntensity = b.glow * 1.6; b.glass.material.color.setHex(b.glow > 0.5 ? 0xffe08a : 0x555b66); b.light.intensity = b.glow * 6; b.sw.rotation.x = (b.glow - 0.5) * 0.5; });
  if (counting) { timer += dt * +$('speed').value; if (timer > 1) { timer = 0; step(1); } } });
function apply(sound) {
  const prev = bulbs.map(b => b.on); bulbs.forEach(b => { b.on = (n >> b.i) & 1; setDigit(b); if (b.on !== prev[b.i]) { A.run(0.25, k => b.g.scale.setScalar(1 + Math.sin(k * PI) * 0.22)); } });
  const carry = bulbs.filter(b => prev[b.i] === 1 && b.on === 0).length;
  if (sound && $('snd').checked) tone(330 + bulbs.filter(b => b.on).length * 55, 0.09, { type: 'triangle', vol: 0.12 });
  info(carry);
}
function info(carry = 0) {
  const bin = n.toString(2).padStart(8, '0'), on = bulbs.filter(b => b.on).map(b => 2 ** b.i).sort((a, b) => b - a);
  $('nL').textContent = n; $('n').value = n; $('speedL').textContent = '1秒に約 ' + (+$('speed').value) + ' ずつ';
  $('big').textContent = bin.slice(0, 4) + ' ' + bin.slice(4); $('sub').textContent = '10進数の ' + n + ' を、2進数（8けた・8ビット）で表したもの';
  $('sD').textContent = n + (on.length ? '（＝ ' + on.join(' ＋ ') + '）' : ''); $('sH').textContent = n.toString(16).toUpperCase().padStart(2, '0'); $('sB').textContent = bulbs.filter(b => b.on).length + ' こ点灯';
  $('resNote').innerHTML = '<strong>コンピュータは、「電気が流れている（1）」「流れていない（0）」の2つの状態だけで、すべての情報を表します。この 0 と 1 だけで数を表す方法が2進数です。</strong><br>'
    + '2進数の各けたは、右から順に 1、2、4、8、16、32、64、128 の重みをもちます（1つ左へいくごとに2倍）。ついている電球の重みを足すと、10進数の数になります。<br>'
    + (on.length ? 'いまは ' + on.join(' ＋ ') + ' ＝ <b>' + n + '</b> です。' : 'いまは、全部消えているので 0 です。') + (carry >= 2 ? '<br>いま、右の ' + carry + ' けたが 1 から 0 にもどり、その左のけたが 1 になりました（<b>くり上がり</b>）。10進数で 99 の次が 100 になるのと同じしくみです。' : '') + '<br>'
    + '0 か 1 かを表す、情報のいちばん小さい単位を<b>ビット</b>、8ビットをまとめたものを<b>1バイト</b>といいます。8ビットでは、0 から 255 までの 256 通りを表せます。<br><span style="font-size:12.5px">※ 16進数は、2進数の4けたを1文字（0〜9、A〜F）にまとめた書き方です。色の指定（例：FF は 255）などで使われます。</span>';
  window.SHARE = '10進数の' + n + 'は、2進数で ' + bin + '💡\n8この電球で、2進数とくり上がりを確かめる👇';
}
function step(d) { n = (n + d + 256) % 256; apply(true); if (n === 255) burst(v, [0, 4, 0], { n: 80 }); }
// 電球をおして切りかえる
const ray = new THREE.Raycaster(), pt = new THREE.Vector2(); let down = null;
v.renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
v.renderer.domElement.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; const r = v.renderer.domElement.getBoundingClientRect(); pt.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(pt, v.camera);
  const hit = ray.intersectObjects(bulbs.map(b => b.g), true)[0]; if (!hit) return; let o = hit.object; while (o.parent && !bulbs.some(b => b.g === o)) o = o.parent; const b = bulbs.find(x => x.g === o); if (!b) return; counting = false; btn(); n ^= 1 << b.i; apply(true); });
const btn = () => $('countBtn').textContent = counting ? '⏸ 止める' : '▶ 1ずつ数える';
$('countBtn').addEventListener('click', () => { counting = !counting; timer = 0.8; btn(); });
$('plusBtn').addEventListener('click', () => { counting = false; btn(); step(1); }); $('zeroBtn').addEventListener('click', () => { counting = false; btn(); n = 0; apply(false); });
$('n').addEventListener('input', () => { counting = false; btn(); n = +$('n').value; apply(false); }); $('speed').addEventListener('input', () => info());
['pointerdown', 'input', 'click'].forEach(ev => document.addEventListener(ev, () => { touched = true; }, true));
apply(false); A.wait(0.8, () => { if (!touched) { counting = true; btn(); } });
