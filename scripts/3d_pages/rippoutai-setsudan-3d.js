import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const DEG = Math.PI / 180, S = 2.2;   // 立方体は ±S
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 0], dist: 13, th: 0.65, ph: 0.45 }, top: { tgt: [0, 0, 0], dist: 13, th: 0, ph: 1.45 }, face: { tgt: [0, 0, 0], dist: 13, th: 0, ph: 0 } },
  camRow: '#camRow', bg: 0xf3f1ea, minDist: 6, maxDist: 30, shadows: false,
});
const { scene } = v;
const plane = new THREE.Plane(new THREE.Vector3(0, -1, 0), 0);
const box = new THREE.BoxGeometry(2 * S, 2 * S, 2 * S);
const cubeMat = new THREE.MeshStandardMaterial({ color: 0x8ec5e8, roughness: 0.8, transparent: true, opacity: 0.28, side: THREE.DoubleSide, depthWrite: false });
const cube = new THREE.Mesh(box, cubeMat); scene.add(cube);
const solidMat = new THREE.MeshStandardMaterial({ color: 0x8ec5e8, roughness: 0.8, side: THREE.DoubleSide, clippingPlanes: [plane] });
const solid = new THREE.Mesh(box, solidMat); solid.visible = false; scene.add(solid);
scene.add(new THREE.LineSegments(new THREE.EdgesGeometry(box), new THREE.LineBasicMaterial({ color: 0x4a4f55 })));
const secMat = new THREE.MeshBasicMaterial({ color: 0xd6352b, side: THREE.DoubleSide, transparent: true, opacity: 0.85, polygonOffset: true, polygonOffsetFactor: -2 });
let sec = null, secLine = null; const dots = [];
const NAMES = 'ABCDEFGH'; // 頂点の名前（上の面 ABCD・下の面 EFGH）
[[-1, 1, 1, 'A'], [1, 1, 1, 'B'], [1, 1, -1, 'C'], [-1, 1, -1, 'D'], [-1, -1, 1, 'E'], [1, -1, 1, 'F'], [1, -1, -1, 'G'], [-1, -1, -1, 'H']].forEach(([x, y, z, n]) => v.label(n, [x * S * 1.08, y * S * 1.08, z * S * 1.08], { sub: true }));

const PRE = [   // 法線の向き n と、原点からのずれ c（n·x = c）
  ['正三角形', [1, 1, 1], 2.0], ['二等辺三角形', [1, 2, 1], 3.0], ['正方形', [0, 1, 0], 0], ['長方形', [1, 0, 1], 0],
  ['ひし形', [1, 1, -2], 0], ['台形', [2, 2, 1], 2], ['五角形', [3, 2, 1], 1], ['正六角形', [1, 1, 1], 0],
];
$('pres').innerHTML = PRE.map(([n], i) => '<button data-i="' + i + '">' + n + '</button>').join('');
let N = new THREE.Vector3(1, 1, 1).normalize(), Dv = 0;
function fromSliders() { const th = +$('th').value * DEG, ph = +$('ph').value * DEG; N.set(Math.sin(th) * Math.cos(ph), Math.cos(th), Math.sin(th) * Math.sin(ph)); Dv = +$('ds').value / 100 * Math.sqrt(3); }
function setPreset(i) {
  const [, n, c] = PRE[i]; N.set(...n); const len = N.length(); N.normalize(); Dv = c / len;
  $('th').value = Math.acos(N.y) / DEG; $('ph').value = Math.atan2(N.z, N.x) / DEG; $('ds').value = Dv / Math.sqrt(3) * 100;
  $('pres').querySelectorAll('button').forEach((b, j) => b.classList.toggle('on', j === i));
}
const EDGES = []; { const V = []; for (const x of [-1, 1]) for (const y of [-1, 1]) for (const z of [-1, 1]) V.push([x, y, z]);
  for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) { let d = 0; for (let k = 0; k < 3; k++) if (V[i][k] !== V[j][k]) d++; if (d === 1) EDGES.push([V[i], V[j]]); } }
function section() {   // 単位立方体（±1）で切り口の頂点を求める
  const n = [N.x, N.y, N.z], pts = [];
  for (const [a, b] of EDGES) {
    const fa = n[0] * a[0] + n[1] * a[1] + n[2] * a[2] - Dv, fb = n[0] * b[0] + n[1] * b[1] + n[2] * b[2] - Dv;
    if (Math.abs(fa) < 1e-9 && Math.abs(fb) < 1e-9) { pts.push(a.slice(), b.slice()); continue; }
    if (fa * fb > 1e-12) continue;
    const t = fa / (fa - fb); if (t < -1e-9 || t > 1 + 1e-9) continue;
    pts.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]);
  }
  const uniq = []; for (const p of pts) if (!uniq.some(q => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]) < 1e-6)) uniq.push(p);
  if (uniq.length < 3) return [];
  const c = uniq.reduce((s, p) => [s[0] + p[0], s[1] + p[1], s[2] + p[2]], [0, 0, 0]).map(x => x / uniq.length);
  const u = new THREE.Vector3(1, 0, 0); if (Math.abs(N.x) > 0.9) u.set(0, 1, 0); u.sub(N.clone().multiplyScalar(u.dot(N))).normalize(); const w = new THREE.Vector3().crossVectors(N, u);
  uniq.sort((p, q) => Math.atan2((p[0] - c[0]) * w.x + (p[1] - c[1]) * w.y + (p[2] - c[2]) * w.z, (p[0] - c[0]) * u.x + (p[1] - c[1]) * u.y + (p[2] - c[2]) * u.z) - Math.atan2((q[0] - c[0]) * w.x + (q[1] - c[1]) * w.y + (q[2] - c[2]) * w.z, (q[0] - c[0]) * u.x + (q[1] - c[1]) * u.y + (q[2] - c[2]) * u.z));
  return uniq;
}
const eq = (a, b) => Math.abs(a - b) < 1e-4 * Math.max(1, a, b);
function classify(P) {
  const n = P.length, side = [], vec = [];
  for (let i = 0; i < n; i++) { const a = P[i], b = P[(i + 1) % n]; const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]]; vec.push(d); side.push(Math.hypot(...d)); }
  const par = (i, j) => { const a = vec[i], b = vec[j]; const cx = a[1] * b[2] - a[2] * b[1], cy = a[2] * b[0] - a[0] * b[2], cz = a[0] * b[1] - a[1] * b[0]; return Math.hypot(cx, cy, cz) < 1e-4 * side[i] * side[j] + 1e-9; };
  const right = (i, j) => Math.abs(vec[i][0] * vec[j][0] + vec[i][1] * vec[j][1] + vec[i][2] * vec[j][2]) < 1e-4;
  if (n === 3) return eq(side[0], side[1]) && eq(side[1], side[2]) ? '正三角形' : (eq(side[0], side[1]) || eq(side[1], side[2]) || eq(side[0], side[2])) ? '二等辺三角形' : '三角形';
  if (n === 4) { const p1 = par(0, 2), p2 = par(1, 3);
    if (p1 && p2) { const allEq = eq(side[0], side[1]); return right(0, 1) ? (allEq ? '正方形' : '長方形') : (allEq ? 'ひし形' : '平行四辺形'); }
    const legs = p1 ? [1, 3] : [0, 2]; return eq(side[legs[0]], side[legs[1]]) ? '等脚台形' : '台形'; }
  if (n === 5) return '五角形';
  if (n === 6) return side.every(s => eq(s, side[0])) ? '正六角形' : '六角形';
  return n + '角形';
}
const WHY = {
  '正三角形': '<strong>3つの面を、同じ角度でななめに切ると正三角形。</strong><br>1つの頂点から同じ長さだけはなれた3点を通る平面です。3辺はどれも正方形の面の上の「ななめの線」で、長さが等しくなります。',
  '二等辺三角形': '<strong>切り口が3つの面を通ると三角形になる。</strong><br>頂点からのきょりが2つだけ同じなら二等辺三角形、3つともちがえばふつうの三角形です。切り口の三角形は、どうやっても直角三角形や鈍角三角形にはなりません。',
  '三角形': '<strong>切り口が3つの面を通ると三角形になる。</strong><br>立方体の切り口の三角形は、かならず3つの角が90°より小さい三角形（鋭角三角形）になります。',
  '正方形': '<strong>面に平行に切ると、切り口は面と同じ正方形。</strong><br>どの高さで切っても同じ大きさです。',
  '長方形': '<strong>向かい合う2本の辺をふくむ平面で切ると長方形。</strong><br>たての長さは1辺、横の長さは面の対角線（1辺×√2）です。面積がいちばん大きい切り口はこの長方形です。',
  'ひし形': '<strong>向かい合う頂点2つと、辺の真ん中2つを通るとひし形。</strong><br>4辺の長さは同じですが、角は直角ではありません。',
  '平行四辺形': '<strong>向かい合う面は平行なので、そこにできる切り口の辺も平行。</strong><br>4つの面を2組の平行な面として通ると、平行四辺形になります。',
  '等脚台形': '<strong>平行な2つの面を通るので、1組の辺が平行になる。</strong><br>上の面と下の面（または向かい合う面）にできる辺は、かならず平行です。',
  '台形': '<strong>平行な2つの面を通るので、1組の辺が平行になる。</strong><br>向かい合う面にできる切り口の辺は、かならず平行です。',
  '五角形': '<strong>5つの面を通ると五角形。</strong><br>向かい合う面にできる辺は平行なので、平行な辺が2組あります。そのため、正五角形にはなりません。',
  '正六角形': '<strong>6本の辺の真ん中を通ると正六角形。</strong><br>立方体の対角線に垂直で、立方体の中心を通る平面です。6つの面すべてを通ります。',
  '六角形': '<strong>6つの面すべてを通ると六角形。</strong><br>向かい合う辺は3組とも平行です。立方体の面は6つなので、七角形より多い切り口はできません。',
};
function update() {
  const a = +$('len').value; $('lenL').textContent = a + ' cm';
  $('thL').textContent = (+$('th').value).toFixed(0) + '°'; $('phL').textContent = (+$('ph').value).toFixed(0) + '°'; $('dsL').textContent = (+$('ds').value).toFixed(0);
  const P = section();
  if (sec) { scene.remove(sec); sec.geometry.dispose(); scene.remove(secLine); secLine.geometry.dispose(); sec = secLine = null; }
  dots.forEach(d => scene.remove(d)); dots.length = 0;
  plane.normal.copy(N).negate(); plane.constant = Dv * S;   // n·x > D の側を消す
  const cut = $('cut').checked; solid.visible = cut; cube.visible = !cut || true; cubeMat.opacity = cut ? 0.08 : 0.28;
  if (P.length < 3) { $('big').textContent = '切れていません'; $('sub').textContent = '平面が立方体の外にあります。「切る位置」を動かしてください。'; ['sN', 'sA', 'sL'].forEach(i => $(i).textContent = '—'); $('resNote').innerHTML = ''; return; }
  const pos = [], idx = []; P.forEach(p => pos.push(p[0] * S, p[1] * S, p[2] * S)); for (let i = 1; i < P.length - 1; i++) idx.push(0, i, i + 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx);
  sec = new THREE.Mesh(g, secMat); scene.add(sec);
  secLine = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(P.map(p => new THREE.Vector3(p[0] * S, p[1] * S, p[2] * S))), new THREE.LineBasicMaterial({ color: 0x8a1410 })); scene.add(secLine);
  P.forEach(p => { const d = new THREE.Mesh(new THREE.SphereGeometry(0.09, 12, 8), new THREE.MeshBasicMaterial({ color: 0x8a1410 })); d.position.set(p[0] * S, p[1] * S, p[2] * S); scene.add(d); dots.push(d); });
  const name = classify(P), k = a / 2;   // ±1 の立方体 → 1辺 a cm
  let area = 0, per = 0; const c = new THREE.Vector3();
  for (let i = 0; i < P.length; i++) { const p = new THREE.Vector3(...P[i]), q = new THREE.Vector3(...P[(i + 1) % P.length]); c.add(new THREE.Vector3().crossVectors(p, q)); per += p.distanceTo(q); }
  area = Math.abs(c.dot(N)) / 2 * k * k; per *= k;
  $('big').textContent = name; $('sub').textContent = '1辺 ' + a + 'cm の立方体を、1つの平面で切ったときの切り口';
  $('sN').textContent = P.length + ' 個'; $('sA').textContent = area.toFixed(2) + ' cm²'; $('sL').textContent = per.toFixed(2) + ' cm';
  $('resNote').innerHTML = WHY[name] || '';
  window.SHARE = '立方体を平面で切ったら、切り口は「' + name + '」（面積' + area.toFixed(1) + 'cm²）🧊\n三角形から六角形まで、3Dで回して確かめられる👇';
}
['th', 'ph', 'ds'].forEach(id => $(id).addEventListener('input', () => { fromSliders(); $('pres').querySelectorAll('button').forEach(b => b.classList.remove('on')); update(); }));
$('len').addEventListener('input', update); $('cut').addEventListener('change', update);
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; setPreset(+b.dataset.i); update(); });
setPreset(7); update();
