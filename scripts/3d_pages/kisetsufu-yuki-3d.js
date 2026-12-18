import { THREE, createView, mat, water } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { side: { tgt: [0, 1.6, 0], dist: 30, th: 0, ph: 0.12 }, persp: { tgt: [0, 1.2, 0], dist: 32, th: 0.5, ph: 0.35 }, top: { tgt: [0, 0, 0], dist: 34, th: 0, ph: 1.45 } },
  camRow: '#camRow', bg: 0x9fbcd6, minDist: 8, maxDist: 80, shadows: false,
});
const { scene } = v;
// 断面：左から 大陸｜日本海｜日本列島（山地）｜太平洋。x は -14〜14
const X0 = -14, X1 = 14, DZ = 5;
const land = x => x < -10 ? 0.5 : x < -9.4 ? 0.5 * (-(x + 9.4) / 0.6) : Math.abs(x) < 4.2 ? Math.max(0, 0.25 + 3.2 * Math.exp(-(x * x) / 3.2) - (Math.abs(x) > 3.6 ? (Math.abs(x) - 3.6) / 0.6 * 0.25 : 0)) : x < -9.4 ? 0 : -0.6;
{ const s = new THREE.Shape(); s.moveTo(X0, -1); for (let x = X0; x <= X1 + 1e-6; x += 0.1) s.lineTo(x, land(x)); s.lineTo(X1, -1); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: DZ, bevelEnabled: false }); g.translate(0, 0, -DZ / 2); scene.add(new THREE.Mesh(g, mat(0x9db586)));
  const sea = (a, b) => { const m = new THREE.Mesh(new THREE.BoxGeometry(b - a, 0.58, DZ * 1.002), water(0.92, 0x2f7fd0)); m.position.set((a + b) / 2, -0.3, 0); scene.add(m); }; sea(-9.4, -4.2); sea(4.2, X1); }
v.label('大陸（ユーラシア）', [-12, 1.0, 0], { sub: true }); v.label('日本海', [-6.8, 0.5, DZ / 2], { sub: true }); v.label('太平洋', [9, 0.5, DZ / 2], { sub: true }); v.label('山地', [0, 3.9, 0], { sub: true });
const lJ = v.label('', [-2.6, 1.6, DZ / 2], { accent: true }), lP = v.label('', [2.6, 1.6, DZ / 2], { accent: true }), lW = v.label('', [0, 6.6, 0]);
const N = 220, wind = new THREE.InstancedMesh(new THREE.SphereGeometry(0.1, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff }), N); scene.add(wind);
const NP = 260, fall = new THREE.InstancedMesh(new THREE.SphereGeometry(0.06, 6, 4), new THREE.MeshBasicMaterial({ color: 0xffffff }), NP); scene.add(fall);
const cloud = new THREE.Group(); scene.add(cloud);
for (let i = 0; i < 9; i++) { const c = new THREE.Mesh(new THREE.SphereGeometry(0.7 + (i % 3) * 0.2, 14, 10), new THREE.MeshBasicMaterial({ color: 0xf4f6f8, transparent: true, opacity: 0.9 })); c.position.set((i % 5) * 0.75 - 1.5, 4.6 + (i % 2) * 0.4, (i % 3 - 1) * 1.3); c.scale.y = 0.6; cloud.add(c); }
const ps = Array.from({ length: N }, (_, i) => ({ u: i / N, h: 0.8 + (i * 7 % 10) / 10 * 2.6, z: ((i * 13) % 20) / 20 * DZ - DZ / 2 }));
const fs = Array.from({ length: NP }, (_, i) => ({ x: (i * 37 % 100) / 100, y: (i * 53 % 100) / 100, z: ((i * 17) % 40) / 40 * DZ - DZ / 2 }));
let sea = 'winter'; const M = new THREE.Matrix4(), C = new THREE.Color(), dry = new THREE.Color(0xf2efe6), wet = new THREE.Color(0x2f7fd0);
$('sea').innerHTML = '<button data-k="winter" class="on">冬（北西の季節風）</button><button data-k="summer">夏（南東の季節風）</button>';
// しめり気（0〜1）：風上の海の上でふえ、山の風上側で雨や雪になってへる
const moist = s => s < 0.16 ? 0.05 : s < 0.36 ? 0.05 + (s - 0.16) / 0.2 * 0.95 : s < 0.5 ? 1 - (s - 0.36) / 0.14 * 0.8 : 0.2;
function setText() {
  const w = sea === 'winter';
  lJ.set(w ? '日本海側：雪や雨' : '日本海側：晴れて気温が上がりやすい'); lP.set(w ? '太平洋側：かわいた晴れ' : '太平洋側：雨が多い'); lW.set(w ? '北西の季節風 →' : '← 南東の季節風');
  cloud.position.x = w ? -1.6 : 1.6;
  $('big').textContent = w ? '日本海側に雪' : '太平洋側に雨'; $('sub').textContent = w ? '冬：大陸からふく北西の季節風が、日本海でしめり気をふくみ、山地にぶつかる' : '夏：太平洋からふく南東の季節風が、しめった空気を運び、山地にぶつかる';
  $('sW').textContent = w ? '北西（大陸 → 太平洋）' : '南東（太平洋 → 大陸）'; $('sJ').textContent = w ? '雪や雨の日が多い' : '晴れの日が多く、気温が高くなることも'; $('sP').textContent = w ? 'かわいた晴れの日が多い' : '雨が多く、むし暑い';
  $('resNote').innerHTML = w ? '<strong>冬の日本海側に雪が多いのは、季節風が日本海の上を通るから。</strong><br>① 冬は、大陸（シベリア）から、冷たくかわいた<b>北西の季節風</b>がふきます。<br>② 日本海には暖流（対馬海流）が流れていて、海面から水蒸気がたくさん出ます。風はここで<span style="color:#2f7fd0;font-weight:800">しめり気</span>をふくみ、雲ができます。<br>③ しめった風が日本列島の山地にぶつかって上にのぼると、冷えて雪や雨をふらせます（日本海側）。<br>④ 山をこえた風はしめり気を失っているので、太平洋側は<span style="color:#b77a12;font-weight:800">かわいた晴れ</span>の日が多くなります（からっ風）。'
    : '<strong>夏は、風の向きが反対になる。</strong><br>① 夏は、太平洋から、あたたかくしめった<b>南東の季節風</b>がふきます。<br>② しめった風が山地にぶつかって上にのぼり、太平洋側に雨をふらせます。<br>③ 山をこえた風は、かわいてあたたかくなっておりてくるので、日本海側は晴れて気温が上がることがあります（フェーン現象）。<br>季節風（モンスーン）は、大陸と海のあたたまり方・冷え方のちがいで起こり、夏と冬で向きが反対になります。';
  $('resNote').innerHTML += '<br><span style="font-size:12.5px">※ 玉の色は風のしめり気（<span style="color:#2f7fd0">青＝しめっている</span>・白＝かわいている）を表します。しくみを見せるための模型で、実さいの雨や雪の量は、地域や年によってちがいます。</span>';
  window.SHARE = (w ? '冬に日本海側で雪が多いのは、北西の季節風が日本海でしめり気をふくむから❄️' : '夏は南東の季節風で太平洋側に雨☔') + '\n季節風と山地のしくみを3Dで👇';
}
v.onFrame((t) => {
  const w = sea === 'winter', sp = $('pause').checked ? 0 : 1; if (sp) T += 0.016;
  for (let i = 0; i < N; i++) { const p = ps[i], s = (p.u + T * 0.05) % 1, x0 = X0 + s * (X1 - X0), x = w ? x0 : -x0; const y = Math.max(0, land(x)) * 0.85 + p.h + Math.sin(T * 2 + i) * 0.05; M.makeTranslation(x, y, p.z); wind.setMatrixAt(i, M); wind.setColorAt(i, C.copy(dry).lerp(wet, moist(s))); }
  wind.instanceMatrix.needsUpdate = true; wind.instanceColor.needsUpdate = true;
  for (let i = 0; i < NP; i++) { const f = fs[i], x = (w ? -1 : 1) * (0.3 + f.x * 3.6), top = 4.3, yy = top - ((f.y + T * (w ? 0.18 : 0.5)) % 1) * (top - Math.max(0, land(x))); M.makeTranslation(x + (w ? Math.sin(T * 3 + i) * 0.08 : 0), yy, f.z); fall.setMatrixAt(i, M); }
  fall.instanceMatrix.needsUpdate = true; fall.material.color.setHex(w ? 0xffffff : 0x4f8fd0);
});
let T = 0;
$('sea').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; sea = b.dataset.k; $('sea').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); setText(); });
setText();
