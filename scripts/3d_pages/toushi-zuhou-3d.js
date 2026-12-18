import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { one: { tgt: [0, 1.6, 0], dist: 26, th: 0, ph: 0 }, two: { tgt: [0, 1.6, 0], dist: 30, th: 0.75, ph: 0 }, three: { tgt: [0, 3, 0], dist: 30, th: 0.75, ph: 0.5 } },
  camRow: '#camRow', bg: 0xeaf0f5, minDist: 8, maxDist: 80, shadows: false,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), mat(0xd9d5cc)); ground.rotation.x = -PI / 2; scene.add(ground);
const road = new THREE.Mesh(new THREE.PlaneGeometry(5, 600), mat(0x9aa0a6)); road.rotation.x = -PI / 2; road.position.y = 0.01; scene.add(road);
// 道の両がわにならぶ建物（全部、x・y・z の向きにそろった直方体）
const B = [[-6, 6, 4, 5, 4], [-6.5, 0, 5, 8, 4], [-6, -6, 4, 4, 4], [-6, -13, 4, 7, 5], [6, 6.5, 4, 3.5, 5], [6.5, 0, 5, 6, 4], [6, -6, 4, 9, 4], [6, -13, 4, 5, 5]];
const cols = [0xe9c9a3, 0xbcd3e2, 0xd8c6e0, 0xcfe0c0, 0xf0d9a0, 0xe6b8a8, 0xc8d4e8, 0xe0d2bc];
const aux = new THREE.Group(); scene.add(aux);
const LM = { x: new THREE.LineBasicMaterial({ color: 0xd6352b, transparent: true, opacity: 0.75 }), y: new THREE.LineBasicMaterial({ color: 0x3f9d5a, transparent: true, opacity: 0.75 }), z: new THREE.LineBasicMaterial({ color: 0x2f7fd0, transparent: true, opacity: 0.75 }) };
const P = { x: [], y: [], z: [] }, FAR = 260;
B.forEach(([x, z, w, h, d], i) => {
  const g = new THREE.BoxGeometry(w, h, d), m = new THREE.Mesh(g, mat(cols[i])); m.position.set(x, h / 2, z); scene.add(m);
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(g), new THREE.LineBasicMaterial({ color: 0x22262b })); e.position.copy(m.position); scene.add(e);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (const yy of [0, h]) { const px = x + sx * w / 2, pz = z + sz * d / 2;
    if (sx === (x < 0 ? 1 : -1)) P.z.push(px, yy, -FAR, px, yy, FAR);      // 道がわの辺だけ：おく行きの線
    if (sz === 1) P.x.push(-FAR, yy, pz, FAR, yy, pz);                    // 手前の面：横の線
    if (yy === 0 && sz === 1) P.y.push(px, -FAR / 3, pz, px, FAR / 2, pz); }   // たての線
});
for (const k of ['x', 'y', 'z']) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P[k], 3)); const l = new THREE.LineSegments(g, LM[k]); l.name = k; aux.add(l); }
// 目の高さの線（水平線）：遠くの大きな輪
const hz = new THREE.Mesh(new THREE.TorusGeometry(2400, 2.2, 6, 200), new THREE.MeshBasicMaterial({ color: 0xe9a23b })); hz.rotation.x = PI / 2; scene.add(hz);
const lH = v.label('目の高さの線（水平線）', [0, 0, -2400], { accent: true });
let last = '';
function classify() {
  const th = ((v.cam.th % (PI / 2)) + PI / 2) % (PI / 2), axis = Math.min(th, PI / 2 - th) < 0.04, flat = Math.abs(v.cam.ph) < 0.03;
  return flat ? (axis ? 1 : 2) : (axis ? 2.5 : 3);
}
function draw(force) {
  const eye = +$('eye').value; for (const k of ['one', 'two']) v.views[k].tgt[1] = eye; v.views.three.tgt[1] = eye;
  $('eyeL').textContent = eye.toFixed(1) + ' m' + (eye < 1 ? '（地面すれすれ）' : eye <= 2 ? '（立った人の目）' : eye < 6 ? '（2階の窓くらい）' : '（屋上くらい）');
  aux.visible = $('aux').checked; hz.visible = lH.show = $('hor').checked;
  const k = classify(), key = k + '|' + eye + '|' + aux.visible; if (!force && key === last) return; last = key;
  const name = k === 1 ? '一点透視図法' : k === 2 ? '二点透視図法' : k === 2.5 ? '二点透視（見下ろし・見上げ）' : '三点透視図法';
  const n = k === 1 ? 1 : k === 3 ? 3 : 2;
  $('big').textContent = name; $('sub').textContent = '消失点（線が集まって見える点）は ' + n + ' つ';
  $('sX').textContent = k === 1 || k === 2.5 ? '平行のまま（集まらない）' : '左か右の消失点に集まる'; $('sZ').textContent = k === 1 || k === 2.5 ? '正面の消失点に集まる' : '反対がわの消失点に集まる'; $('sY').textContent = k === 1 || k === 2 ? '平行のまま（まっすぐ、たて）' : '上か下の消失点に集まる';
  const why = k === 1 ? '建物の<b>正面をまっすぐ</b>見ています。<span style="color:#2f7fd0;font-weight:800">おく行きの線（青）</span>だけが、目の高さの線の上の<b>1点</b>に集まります。横の線とたての線は、画面と平行なので集まりません。ろうか、道路、線路の絵に向いています。'
    : k === 2 ? '建物を<b>ななめ（かど）</b>から見ています。<span style="color:#d6352b;font-weight:800">横の線（赤）</span>と<span style="color:#2f7fd0;font-weight:800">おく行きの線（青）</span>が、目の高さの線の上の<b>左右2つの点</b>に、それぞれ集まります。たての線はまっすぐのままです。建物の外観をかくときによく使います。'
    : k === 3 ? '建物をななめから、さらに<b>見下ろして（または見上げて）</b>います。横・おく行きに加えて、<span style="color:#3f9d5a;font-weight:800">たての線（緑）</span>も上か下の1点に集まり、消失点は<b>3つ</b>になります。高いビルを見上げたり、空から見下ろしたりする絵に使います。'
    : '正面から見下ろして（見上げて）います。おく行きの線とたての線が、それぞれ1点に集まります。';
  $('resNote').innerHTML = '<strong>平行な線は、遠くで1つの点（消失点）に集まって見える。</strong><br>' + why + '<br><b>目の高さを変えると</b>、水平線の位置が変わります。目より高い所は見上げる形（下の面が見える）、目より低い所は見下ろす形（上の面が見える）になります。水平な線の消失点は、いつも<span style="color:#b77a12;font-weight:800">目の高さの線</span>の上にあります。<br>画面をドラッグして向きを変えると、消失点の数が変わるのが分かります。';
  window.SHARE = name + '：消失点は' + n + 'つ🎨\n建物を回して、一点・二点・三点透視のちがいを3Dで見る👇';
}
$('eye').addEventListener('input', () => { const e = +$('eye').value; v.goal.tgt.y = e; draw(true); });
$('aux').addEventListener('change', () => draw(true)); $('hor').addEventListener('change', () => draw(true));
v.onFrame(() => { const e = +$('eye').value, cy = v.cam.tgt.y + v.cam.dist * Math.sin(v.cam.ph); hz.position.y = cy; lH.at(-2400 * Math.sin(v.cam.th), cy, -2400 * Math.cos(v.cam.th)); void e; draw(false); });
draw(true);
